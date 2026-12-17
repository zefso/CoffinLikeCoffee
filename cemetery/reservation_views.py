import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Case, CharField, Q, Value, When
from django.db.models.functions import Cast, Concat
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from .forms import ReservationForm
from .map_views import LEVELS
from .models import Place, Reservation
from .panel_forms import ManagerReservationForm, ReservationContactForm
from .permissions import is_manager, manager_required
from .reservations import (
    CAPACITY_FEES,
    LEVEL_OFFERS,
    PACKAGES,
    REINFORCED_FEE,
    ReservationConflict,
    cancel_reservation,
    create_reservation,
)


def money(amount):
    return f"{amount:,}".replace(",", " ") + " zł"


@require_GET
def reservation_create(request):
    context = {
        "levels": [
            {
                "id": level,
                "name": LEVELS[level],
                "price": money(offer["price"]),
                "benefits": offer["benefits"],
            }
            for level, offer in LEVEL_OFFERS.items()
        ],
        "packages": [
            {
                "id": value,
                "name": label,
                "fee": money(PACKAGES[value]["fee"]),
                "description": PACKAGES[value]["description"],
            }
            for value, label in Reservation.Package.choices
        ],
        "kinds": Place._meta.get_field("kind").choices,
        "capacities": [
            {"id": value, "name": label, "fee": money(CAPACITY_FEES[value])}
            for value, label in Place._meta.get_field("capacity").choices
        ],
        "reinforced_fee": money(REINFORCED_FEE),
        "pricing": {
            "levels": {level: LEVEL_OFFERS[level]["price"] for level in LEVEL_OFFERS},
            "levelNames": LEVELS,
            "packages": {key: value["fee"] for key, value in PACKAGES.items()},
            "packageNames": dict(Reservation.Package.choices),
            "capacity": CAPACITY_FEES,
            "reinforced": REINFORCED_FEE,
        },
        "login_url": settings.LOGIN_URL,
    }
    return render(request, "cemetery/reservation_new.html", context)


@require_POST
def reservations_api(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Zaloguj się, aby zarezerwować."}, status=401)
    try:
        payload = json.loads(request.body)
    except ValueError:
        payload = None
    if not isinstance(payload, dict):
        return JsonResponse({"error": "Nieprawidłowe dane."}, status=400)
    form = ReservationForm(payload)
    if not form.is_valid():
        errors = form.errors.get_json_data()
        return JsonResponse(
            {"errors": {key: value[0]["message"] for key, value in errors.items()}},
            status=400,
        )
    try:
        reservation = create_reservation(request.user, **form.cleaned_data)
    except ReservationConflict as error:
        return JsonResponse({"error": str(error)}, status=409)
    response = JsonResponse(
        {
            "id": reservation.pk,
            "code": reservation.place.code,
            "price": reservation.price,
            "url": f"{reverse('my_reservations')}?nowa={reservation.pk}",
        },
        status=201,
    )
    response["Cache-Control"] = "no-store"
    return response


@login_required
@require_GET
def my_reservations(request):
    reservations = request.user.reservations.select_related("place")
    for reservation in reservations:
        reservation.level_name = LEVELS.get(reservation.place.level, "")
        reservation.benefits = LEVEL_OFFERS.get(reservation.place.level, {}).get(
            "benefits", []
        )
        reservation.price_label = money(reservation.price)
    return render(
        request,
        "cemetery/my_reservations.html",
        {
            "reservations": reservations,
            "new_id": request.GET.get("nowa", ""),
            "cancelled_id": request.GET.get("anulowana", ""),
        },
    )


@login_required
@require_POST
def reservation_cancel(request, pk):
    filters = {"pk": pk, "status": Reservation.Status.ACTIVE}
    if not is_manager(request.user):
        filters["customer"] = request.user
    reservation = get_object_or_404(Reservation, **filters)
    cancel_reservation(reservation)
    if is_manager(request.user) and request.POST.get("from") == "panel":
        return redirect("manager_reservations")
    return redirect(f"{reverse('my_reservations')}?anulowana={pk}")


@manager_required
@require_GET
def manager_reservations(request):
    return manager_reservations_response(request)


def place_code_expression():
    """Odpowiednik Place.code w SQL, także dla podziemia i numerów > 99."""

    def padded(field):
        value = Cast(field, CharField())
        return Case(
            When(**{f"{field}__lt": 10}, then=Concat(Value("0"), value)),
            default=value,
            output_field=CharField(),
        )

    prefix = Case(
        When(place__floor=0, then=Value("")),
        default=Concat(Value("P"), Cast("place__floor", CharField()), Value("/")),
        output_field=CharField(),
    )
    return Concat(
        prefix,
        Cast("place__level", CharField()),
        Value("-"),
        "place__sector",
        Value("-"),
        padded("place__row"),
        Value("-"),
        padded("place__number"),
        output_field=CharField(),
    )


def search_id(value):
    # Nie przekazujemy do bazy dowolnie długich liczb wpisanych w wyszukiwarce.
    if value.isascii() and value.isdigit() and len(value) <= 19:
        number = int(value)
        if 0 < number <= 2**63 - 1:
            return number
    return None


def manager_reservations_response(
    request, *, create_form=None, edit_form=None, editing_id=None, status_code=200
):
    status = request.GET.get("status", "").strip()
    q = request.GET.get("q", "").strip()
    customer_q = request.GET.get("customer", "").strip()

    reservations = Reservation.objects.select_related("place", "customer").order_by(
        "-id"
    )
    if status in Reservation.Status.values:
        reservations = reservations.filter(status=status)

    if q:
        res_query = (
            Q(place_code__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
            | Q(phone__icontains=q)
            | Q(beneficiary_first_name__icontains=q)
            | Q(beneficiary_last_name__icontains=q)
            | Q(customer__username__icontains=q)
            | Q(customer__email__icontains=q)
            | Q(customer__first_name__icontains=q)
            | Q(customer__last_name__icontains=q)
        )
        reservation_id = search_id(q.lstrip("#"))
        if reservation_id:
            res_query |= Q(pk=reservation_id)
        reservations = reservations.alias(place_code=place_code_expression()).filter(
            res_query
        )

    if customer_q:
        cust_query = (
            Q(customer__username__icontains=customer_q)
            | Q(customer__email__icontains=customer_q)
            | Q(customer__first_name__icontains=customer_q)
            | Q(customer__last_name__icontains=customer_q)
        )
        customer_id = search_id(customer_q)
        if customer_id:
            cust_query |= Q(customer__pk=customer_id)
        reservations = reservations.filter(cust_query)

    for reservation in reservations:
        reservation.edit_form = (
            edit_form
            if reservation.pk == editing_id
            else ReservationContactForm(
                instance=reservation, auto_id=f"reservation-{reservation.pk}-%s"
            )
        )
    return render(
        request,
        "cemetery/manager_reservations.html",
        {
            "reservations": reservations,
            "status": status,
            "statuses": Reservation.Status.choices,
            "q": q,
            "customer_q": customer_q,
            "create_form": (
                create_form if create_form is not None else ManagerReservationForm()
            ),
            "editing_id": editing_id,
        },
        status=status_code,
    )


@manager_required
@require_POST
def manager_reservation_create(request):
    form = ManagerReservationForm(request.POST)
    if not form.is_valid():
        return manager_reservations_response(request, create_form=form, status_code=400)
    data = form.cleaned_data.copy()
    customer = data.pop("customer_id")
    try:
        create_reservation(customer, **data)
        messages.success(request, "Dodano nową rezerwację.")
    except ReservationConflict as error:
        form.add_error(None, str(error))
        return manager_reservations_response(request, create_form=form, status_code=409)
    return redirect("manager_reservations")


@manager_required
@require_POST
@transaction.atomic
def manager_reservation_edit(request, pk):
    reservation = get_object_or_404(
        Reservation.objects.select_for_update().select_related("place"), pk=pk
    )
    form = ReservationContactForm(
        request.POST, instance=reservation, auto_id=f"reservation-{pk}-%s"
    )
    if not form.is_valid():
        return manager_reservations_response(
            request, edit_form=form, editing_id=pk, status_code=400
        )
    form.save()
    messages.success(request, f"Zapisano zmiany w rezerwacji #{reservation.pk}.")
    return redirect("manager_reservations")


@manager_required
@require_POST
@transaction.atomic
def manager_reservation_delete(request, pk):
    reservation = get_object_or_404(
        Reservation.objects.select_for_update().select_related("place"), pk=pk
    )
    cancel_reservation(reservation)
    reservation.delete()
    messages.success(request, f"Usunięto rezerwację #{pk}.")
    return redirect("manager_reservations")


@manager_required
@require_POST
def place_mark_occupied(request, pk):
    updated = Place.objects.filter(pk=pk, status=Place.Status.RESERVED).update(
        status=Place.Status.OCCUPIED
    )
    if updated:
        messages.success(request, "Oznaczono miejsce jako zajęte.")
    else:
        messages.warning(
            request, "Można oznaczyć jako zajęte tylko zarezerwowane miejsce."
        )
    return redirect("manager_reservations")
