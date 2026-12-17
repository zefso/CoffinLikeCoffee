from django import forms
from django.contrib.auth import get_user_model, password_validation

from .forms import ReservationForm
from .models import Reservation

ROLE_CHOICES = ("Klient", "Zarządca", "Administrator")
CONTACT_LABELS = {
    "first_name": "Imię rezerwującego",
    "last_name": "Nazwisko rezerwującego",
    "email": "E-mail",
    "phone": "Telefon",
    "beneficiary_first_name": "Imię osoby, dla której jest miejsce",
    "beneficiary_last_name": "Nazwisko osoby, dla której jest miejsce",
}


class ManagerReservationForm(ReservationForm):
    customer_id = forms.ModelChoiceField(
        label="Konto klienta",
        queryset=get_user_model().objects.filter(is_active=True).order_by("username"),
        empty_label="Wybierz klienta",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        labels = {
            **CONTACT_LABELS,
            "level": "Strefa cenowa",
            "package": "Pakiet",
            "kind": "Typ miejsca",
            "capacity": "Pojemność",
            "reinforced": "Grunt wzmocniony",
            "sector": "Sektor",
            "row": "Rząd",
            "place": "Identyfikator miejsca",
            "pesel": "PESEL rezerwującego",
            "for_self": "Rezerwacja dla siebie",
            "beneficiary_pesel": "PESEL osoby, dla której jest miejsce",
        }
        for name, label in labels.items():
            self.fields[name].label = label
        self.order_fields(["customer_id", *labels])
        self.fields["sector"].help_text = "Wypełnij tylko dla pakietu Sektor lub Rząd."
        self.fields["row"].help_text = "Wypełnij tylko dla pakietu Rząd."
        self.fields["place"].help_text = "Wypełnij tylko dla pakietu Wybrane miejsce."


class ReservationContactForm(forms.ModelForm):
    phone = forms.RegexField(r"^\+?[0-9 ]{9,19}$", max_length=20, label="Telefon")

    class Meta:
        model = Reservation
        fields = tuple(CONTACT_LABELS)
        labels = CONTACT_LABELS


class AdminUserForm(forms.ModelForm):
    password = forms.CharField(label="Hasło", widget=forms.PasswordInput)
    role = forms.ChoiceField(
        label="Rola", choices=[(role, role) for role in ROLE_CHOICES]
    )

    class Meta:
        model = get_user_model()
        fields = ("username", "email")
        labels = {"username": "Login", "email": "E-mail"}

    def clean(self):
        data = super().clean()
        if data.get("password"):
            user = get_user_model()(
                username=data.get("username", ""), email=data.get("email", "")
            )
            try:
                password_validation.validate_password(data["password"], user=user)
            except forms.ValidationError as error:
                self.add_error("password", error)
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user
