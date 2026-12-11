from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, User
from django.db import transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .models import Place
from .permissions import admin_required, is_admin

ROLE_CHOICES = ("Klient", "Zarządca", "Administrator")


def home(request):
    counts = dict(Place.objects.values_list("level").annotate(total=Count("pk")))
    context = {
        "levels": [
            {
                "id": 1,
                "name": "Ogród Pamięci",
                "level": "Strefa 01",
                "description": "Cichy, pełen zieleni ogród dla tych, których wspominamy z najcieplejszym uśmiechem.",
                "spots": f"Liczba miejsc: {counts.get(1, 0)}",
                "accent": "sage",
                "icon": "✦",
            },
            {
                "id": 2,
                "name": "Taras Ciszy",
                "level": "Strefa 02",
                "description": "Przestrzeń światła i kamienia, z widokiem na spokojne alejki cmentarza.",
                "spots": f"Liczba miejsc: {counts.get(2, 0)}",
                "accent": "lavender",
                "icon": "◒",
            },
            {
                "id": 3,
                "name": "Galeria Wspomnień",
                "level": "Strefa 03",
                "description": "Kameralna galeria urn i pamiątek, zaprojektowana z myślą o rodzinnych historiach.",
                "spots": f"Liczba miejsc: {counts.get(3, 0)}",
                "accent": "ochre",
                "icon": "✺",
            },
        ],
        "stats": [
            {"value": len(counts), "label": "strefy pamięci"},
            {"value": sum(counts.values()), "label": "miejsc na wszystkich piętrach"},
            {"value": "24/7", "label": "dostęp online"},
        ],
    }
    return render(request, "cemetery/home.html", context)


class ClientRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        label="Adres e-mail",
        required=True,
    )
    first_name = forms.CharField(
        label="Imię",
        max_length=150,
        required=True,
    )
    last_name = forms.CharField(
        label="Nazwisko",
        max_length=150,
        required=True,
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"].strip()
        user.first_name = self.cleaned_data["first_name"].strip()
        user.last_name = self.cleaned_data["last_name"].strip()
        if commit:
            user.save()
            self.save_m2m()
        return user


def register(request):
    if request.user.is_authenticated:
        return redirect("my_reservations")

    if request.method == "POST":
        form = ClientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            client_group, _ = Group.objects.get_or_create(name="Klient")
            user.groups.add(client_group)
            login(request, user)
            messages.success(request, "Konto zostało utworzone.")
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("my_reservations")
    else:
        form = ClientRegistrationForm()

    return render(request, "cemetery/register.html", {"form": form})


def _ensure_role_groups():
    client_group, _ = Group.objects.get_or_create(name="Klient")
    manager_group, _ = Group.objects.get_or_create(name="Zarządca")
    admin_group, _ = Group.objects.get_or_create(name="Administrator")
    return {
        "Klient": client_group,
        "Zarządca": manager_group,
        "Administrator": admin_group,
    }


def _primary_role(user):
    names = set(user.groups.values_list("name", flat=True))
    if user.is_superuser or "Administrator" in names:
        return "Administrator"
    if "Zarządca" in names:
        return "Zarządca"
    return "Klient"


def _can_manage_target(actor, target):
    if target.pk == actor.pk:
        return False
    if target.is_superuser or target.groups.filter(name="Administrator").exists():
        return False
    return True


def _active_admins_count():
    active_users = User.objects.filter(is_active=True)
    admin_ids = set(
        active_users.filter(groups__name="Administrator").values_list("pk", flat=True)
    )
    superuser_ids = set(
        active_users.filter(is_superuser=True).values_list("pk", flat=True)
    )
    return len(admin_ids | superuser_ids)


@admin_required
@require_http_methods(["GET", "POST"])
def admin_users(request):
    groups = _ensure_role_groups()

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        role = request.POST.get("role", "Klient").strip()
        if role not in ROLE_CHOICES:
            role = "Klient"

        if not username or not password:
            messages.error(request, "Login i hasło są wymagane.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Użytkownik o podanym loginie już istnieje.")
        else:
            with transaction.atomic():
                new_user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    is_active=True,
                )
                new_user.groups.set([groups[role]])
            messages.success(
                request, f"Utworzono konto użytkownika „{username}” z rolą {role}."
            )
            return redirect("admin_users")

    raw_users = list(User.objects.prefetch_related("groups").order_by("username"))
    users_data = []
    for u in raw_users:
        group_names = [g.name for g in u.groups.all()]
        users_data.append(
            {
                "obj": u,
                "group_names": group_names,
                "current_role": _primary_role(u),
                "is_admin_account": u.is_superuser or ("Administrator" in group_names),
                "can_manage": _can_manage_target(request.user, u),
            }
        )

    return render(
        request,
        "cemetery/admin_users.html",
        {
            "users_data": users_data,
            "role_choices": ROLE_CHOICES,
        },
    )


@admin_required
@require_POST
@transaction.atomic
def admin_change_role(request, user_id):
    groups = _ensure_role_groups()
    target = get_object_or_404(User, pk=user_id)
    new_role = request.POST.get("role", "").strip()

    if new_role not in ROLE_CHOICES:
        messages.error(request, "Wybrano nieprawidłową rolę.")
        return redirect("admin_users")

    if not _can_manage_target(request.user, target):
        messages.error(
            request,
            "Nie można zmienić roli innego administratora ani własnego konta z tego panelu.",
        )
        return redirect("admin_users")

    target.groups.remove(groups["Klient"], groups["Zarządca"], groups["Administrator"])
    target.groups.add(groups[new_role])
    messages.success(
        request, f"Zmieniono rolę użytkownika „{target.username}” na {new_role}."
    )
    return redirect("admin_users")


@admin_required
@require_POST
@transaction.atomic
def admin_toggle_active(request, user_id):
    target = get_object_or_404(User, pk=user_id)

    if not _can_manage_target(request.user, target):
        messages.error(
            request,
            "Nie można zmieniać statusu innego administratora ani własnego konta.",
        )
        return redirect("admin_users")

    if target.is_active and is_admin(target) and _active_admins_count() <= 1:
        messages.error(
            request,
            "Nie można dezaktywować ostatniego aktywnego administratora.",
        )
        return redirect("admin_users")

    target.is_active = not target.is_active
    target.save(update_fields=["is_active"])
    state_label = "aktywowane" if target.is_active else "dezaktywowane"
    messages.success(request, f"Konto „{target.username}” zostało {state_label}.")
    return redirect("admin_users")