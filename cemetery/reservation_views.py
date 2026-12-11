import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from .forms import ReservationForm
from .map_views import LEVELS
from .models import Place, Reservation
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
    status = request.GET.get("status", "").strip()
    q = request.GET.get("q", "").strip()
    customer_q = request.GET.get("customer", "").strip()

    reservations = Reservation.objects.select_related("place", "customer").order_by("-id")
    if status in Reservation.Status.values:
        reservations = reservations.filter(status=status)

    if q:
        res_query = (
            Q(place__code__icontains=q)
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
        cleaned_id = q.lstrip("#")
        if cleaned_id.isdigit():
            res_query |= Q(pk=int(cleaned_id))
        reservations = reservations.filter(res_query)

    if customer_q:
        cust_query = (
            Q(customer__username__icontains=customer_q)
            | Q(customer__email__icontains=customer_q)
            | Q(customer__first_name__icontains=customer_q)
            | Q(customer__last_name__icontains=customer_q)
        )
        if customer_q.isdigit():
            cust_query |= Q(customer__pk=int(customer_q))
        reservations = reservations.filter(cust_query)

    return render(
        request,
        "cemetery/manager_reservations.html",
        {
            "reservations": reservations,
            "status": status,
            "statuses": Reservation.Status.choices,
            "q": q,
            "customer_q": customer_q,
            "users": get_user_model().objects.filter(is_active=True).order_by("username"),
        },
    )


@manager_required
@require_POST
def manager_reservation_create(request):
    customer_id = request.POST.get("customer_id")
    customer = get_object_or_404(get_user_model(), pk=customer_id, is_active=True)
    payload = {
        "level": request.POST.get("level"),
        "package": request.POST.get("package"),
        "kind": request.POST.get("kind"),
        "capacity": request.POST.get("capacity"),
        "reinforced": request.POST.get("reinforced") == "on",
        "sector": request.POST.get("sector", ""),
        "row": request.POST.get("row") or None,
        "place": request.POST.get("place") or None,
        "first_name": request.POST.get("first_name", ""),
        "last_name": request.POST.get("last_name", ""),
        "email": request.POST.get("email", ""),
        "phone": request.POST.get("phone", ""),
        "pesel": request.POST.get("pesel", ""),
        "for_self": request.POST.get("for_self") == "on",
        "beneficiary_first_name": request.POST.get("beneficiary_first_name", ""),
        "beneficiary_last_name": request.POST.get("beneficiary_last_name", ""),
        "beneficiary_pesel": request.POST.get("beneficiary_pesel", ""),
    }
    form = ReservationForm(payload)
    if not form.is_valid():
        for field, errs in form.errors.items():
            messages.error(request, f"{field}: {errs[0]}")
        return redirect("manager_reservations")
    try:
        create_reservation(customer, **form.cleaned_data)
        messages.success(request, "Dodano nową rezerwację.")
    except ReservationConflict as error:
        messages.error(request, str(error))
    return redirect("manager_reservations")


@manager_required
@require_POST
@transaction.atomic
def manager_reservation_edit(request, pk):
    reservation = get_object_or_404(
        Reservation.objects.select_for_update().select_related("place"), pk=pk
    )
    first_name = request.POST.get("first_name", "").strip()
    last_name = request.POST.get("last_name", "").strip()
    email = request.POST.get("email", "").strip()
    phone = request.POST.get("phone", "").strip()
    beneficiary_first_name = request.POST.get("beneficiary_first_name", "").strip()
    beneficiary_last_name = request.POST.get("beneficiary_last_name", "").strip()

    if not all(
        [
            first_name,
            last_name,
            email,
            phone,
            beneficiary_first_name,
            beneficiary_last_name,
        ]
    ):
        messages.error(
            request, "Wszystkie wymagane pola rezerwacji muszą być wypełnione."
        )
        return redirect("manager_reservations")

    reservation.first_name = first_name
    reservation.last_name = last_name
    reservation.email = email
    reservation.phone = phone
    reservation.beneficiary_first_name = beneficiary_first_name
    reservation.beneficiary_last_name = beneficiary_last_name
    reservation.save(
        update_fields=[
            "first_name",
            "last_name",
            "email",
            "phone",
            "beneficiary_first_name",
            "beneficiary_last_name",
        ]
    )
    messages.success(request, f"Zapisano zmiany w rezerwacji #{reservation.pk}.")
    return redirect("manager_reservations")


@manager_required
@require_POST
@transaction.atomic
def manager_reservation_delete(request, pk):
    reservation = get_object_or_404(
        Reservation.objects.select_for_update().select_related("place"), pk=pk
    )
    if (
        reservation.status == Reservation.Status.ACTIVE
        and reservation.place.status == Place.Status.RESERVED
    ):
        reservation.place.status = Place.Status.AVAILABLE
        reservation.place.save(update_fields=["status"])
    reservation.delete()
    messages.success(request, f"Usunięto rezerwację #{pk}.")
    return redirect("manager_reservations")


@manager_required
@require_POST
def place_mark_occupied(request, pk):
    Place.objects.filter(pk=pk, status=Place.Status.RESERVED).update(
        status=Place.Status.OCCUPIED
    )
    return redirect("manager_reservations")