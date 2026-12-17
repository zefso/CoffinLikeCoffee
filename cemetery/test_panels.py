from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import Client, TestCase
from django.urls import reverse

from .models import Place, Reservation
from .panel_forms import CONTACT_LABELS


class PanelRegressionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.customer = User.objects.create_user("klient", password="test-pass")
        cls.manager = User.objects.create_user("zarzadca", password="test-pass")
        cls.admin = User.objects.create_user("administrator", password="test-pass")
        cls.superuser = User.objects.create_superuser("super", password="test-pass")
        for user, role in [(cls.manager, "Zarządca"), (cls.admin, "Administrator")]:
            user.groups.add(Group.objects.get_or_create(name=role)[0])
        cls.place = Place.objects.create(
            floor=-2,
            level=1,
            sector="TEST",
            row=12,
            number=106,
            kind="adult",
            capacity="single",
            ground="standard",
            status="reserved",
        )
        cls.reservation = Reservation.objects.create(
            customer=cls.customer,
            place=cls.place,
            package="place",
            price=3200,
            first_name="Anna",
            last_name="Nowak",
            email="anna@example.com",
            phone="500600700",
            beneficiary_first_name="Jan",
            beneficiary_last_name="Kowalski",
        )

    def setUp(self):
        self.client.force_login(self.manager)

    def test_manager_search_matches_code_contact_id_and_customer_with_status(self):
        url = reverse("manager_reservations")
        for q in [
            self.place.code,
            "P-2/1-TEST",
            "Anna",
            "anna@example.com",
            f"#{self.reservation.pk}",
        ]:
            with self.subTest(q=q):
                response = self.client.get(
                    url, {"q": q, "status": "active", "customer": "klient"}
                )
                self.assertEqual(
                    list(response.context["reservations"]), [self.reservation]
                )
        for params in [
            {"status": "cancelled"},
            {"q": "brak"},
            {"customer": "brak"},
            {"q": "9" * 5000},
        ]:
            response = self.client.get(url, params)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(list(response.context["reservations"]), [])

    def test_search_uses_same_padded_surface_code_as_map(self):
        self.place.floor, self.place.row, self.place.number = 0, 1, 2
        self.place.save()
        response = self.client.get(
            reverse("manager_reservations"), {"q": self.place.code}
        )
        self.assertEqual(list(response.context["reservations"]), [self.reservation])

    def test_header_links_follow_roles(self):
        for user, manager_link, admin_link in [
            (self.customer, False, False),
            (self.manager, True, False),
            (self.admin, True, True),
            (self.superuser, True, True),
        ]:
            with self.subTest(user=user.username):
                self.client.force_login(user)
                content = self.client.get("/mapa/").content.decode()
                self.assertEqual('href="/panel/rezerwacje/"' in content, manager_link)
                self.assertEqual('href="/panel/uzytkownicy/"' in content, admin_link)

    def test_manager_actions_require_role_post_and_csrf(self):
        urls = [
            reverse("manager_reservation_create"),
            reverse("manager_reservation_edit", args=[self.reservation.pk]),
            reverse("manager_reservation_delete", args=[self.reservation.pk]),
            reverse("place_mark_occupied", args=[self.place.pk]),
        ]
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.manager)
        customer = Client()
        customer.force_login(self.customer)
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 405)
                self.assertEqual(customer.post(url).status_code, 403)
                self.assertEqual(csrf.post(url).status_code, 403)
        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.status, "active")

    def test_cancel_from_panel_returns_to_panel_and_releases_reserved_place(self):
        response = self.client.post(
            reverse("reservation_cancel", args=[self.reservation.pk]), {"from": "panel"}
        )
        self.assertRedirects(response, reverse("manager_reservations"))
        self.place.refresh_from_db()
        self.assertEqual(self.place.status, "available")

    def test_delete_uses_cancellation_rules_for_occupied_place(self):
        self.place.status = "occupied"
        self.place.save()
        response = self.client.post(
            reverse("manager_reservation_delete", args=[self.reservation.pk])
        )
        self.assertRedirects(response, reverse("manager_reservations"))
        self.assertFalse(Reservation.objects.filter(pk=self.reservation.pk).exists())
        self.place.refresh_from_db()
        self.assertEqual(self.place.status, "occupied")

    def test_deleting_cancelled_history_does_not_release_new_reservation(self):
        self.reservation.status = "cancelled"
        self.reservation.save()
        self.client.post(
            reverse("manager_reservation_delete", args=[self.reservation.pk])
        )
        self.place.refresh_from_db()
        self.assertEqual(self.place.status, "reserved")

    def test_available_place_cannot_be_marked_occupied(self):
        self.place.status = "available"
        self.place.save()
        response = self.client.post(
            reverse("place_mark_occupied", args=[self.place.pk]), follow=True
        )
        self.assertContains(response, "tylko zarezerwowane miejsce")
        self.place.refresh_from_db()
        self.assertEqual(self.place.status, "available")

    def test_edit_validates_contact_and_preserves_input_on_error(self):
        url = reverse("manager_reservation_edit", args=[self.reservation.pk])
        data = {field: getattr(self.reservation, field) for field in CONTACT_LABELS}
        for field, value in [
            ("email", "zly"),
            ("phone", "abc"),
            ("first_name", "A" * 81),
        ]:
            response = self.client.post(url, {**data, field: value})
            self.assertEqual(response.status_code, 400)
            self.assertContains(response, 'aria-invalid="true"', status_code=400)
            self.reservation.refresh_from_db()
            self.assertEqual(getattr(self.reservation, field), data[field])
        response = self.client.post(url, {**data, "email": "nowy@example.com"})
        self.assertRedirects(response, reverse("manager_reservations"))
        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.email, "nowy@example.com")

    def create_data(self):
        return {
            "customer_id": self.customer.pk,
            "level": 1,
            "package": "place",
            "kind": "adult",
            "capacity": "single",
            "place": self.place.pk,
            "first_name": "Anna",
            "last_name": "Nowak",
            "email": "anna@example.com",
            "phone": "500600700",
            "pesel": "80051712345",
            "for_self": "on",
        }

    def test_create_reservation_reuses_validation_price_and_conflict_handling(self):
        url = reverse("manager_reservation_create")
        data = self.create_data()
        invalid = self.client.post(url, {**data, "customer_id": "zly"})
        self.assertEqual(invalid.status_code, 400)
        self.assertContains(invalid, "anna@example.com", status_code=400)
        conflict = self.client.post(url, data)
        self.assertEqual(conflict.status_code, 409, conflict.context["create_form"].errors)
        self.assertContains(conflict, "nie jest już wolne", status_code=409)
        self.reservation.delete()
        self.place.status = "available"
        self.place.save()
        self.assertRedirects(
            self.client.post(url, data), reverse("manager_reservations")
        )
        saved = Reservation.objects.get(place=self.place)
        self.assertEqual((saved.customer, saved.price), (self.customer, 4700))
        self.assertEqual(saved.beneficiary_first_name, "Anna")

    def test_customer_sees_booking_contact_and_working_dialog_markup(self):
        self.client.force_login(self.customer)
        response = self.client.get(reverse("my_reservations"))
        for text in [
            "Anna Nowak",
            "anna@example.com",
            "500600700",
            'id="cancel-text"',
            'id="cancel-keep"',
            'id="cancel-confirm"',
        ]:
            self.assertContains(response, text)
        self.assertNotContains(response, "[cite:")
        self.client.force_login(self.manager)
        self.assertContains(
            self.client.get(reverse("manager_reservations")), 'id="cancel-confirm"'
        )

    def test_admin_form_validates_account_and_shows_errors(self):
        self.client.force_login(self.admin)
        url = reverse("admin_users")
        for data in [
            {"username": "zly login", "email": "a@example.com", "role": "Klient"},
            {"username": "nowy", "email": "zly", "role": "Klient"},
            {"username": "nowy", "email": "a@example.com", "role": "Nieznana"},
            {"username": "klient", "email": "a@example.com", "role": "Klient"},
        ]:
            self.assertEqual(
                self.client.post(url, {**data, "password": "test-pass"}).status_code,
                400,
            )
        response = self.client.post(
            url,
            {"username": "nowy", "password": "test-pass", "role": "Klient"},
            follow=True,
        )
        self.assertContains(response, "Utworzono konto użytkownika")
        self.assertTrue(
            get_user_model().objects.get(username="nowy").check_password("test-pass")
        )

    def test_admin_can_change_role_and_deactivate_customer_but_protects_admins(self):
        self.client.force_login(self.admin)
        self.client.post(
            reverse("admin_change_role", args=[self.customer.pk]), {"role": "Zarządca"}
        )
        self.assertTrue(self.customer.groups.filter(name="Zarządca").exists())
        self.client.post(reverse("admin_toggle_active", args=[self.customer.pk]))
        self.customer.refresh_from_db()
        self.assertFalse(self.customer.is_active)
        self.assertFalse(Client().login(username="klient", password="test-pass"))
        for protected in [self.admin, self.superuser]:
            self.client.post(reverse("admin_toggle_active", args=[protected.pk]))
            self.client.post(
                reverse("admin_change_role", args=[protected.pk]), {"role": "Klient"}
            )
            protected.refresh_from_db()
            self.assertTrue(protected.is_active)
        self.assertTrue(self.admin.groups.filter(name="Administrator").exists())

    def test_manager_cannot_manage_accounts(self):
        urls = [
            reverse("admin_users"),
            reverse("admin_change_role", args=[self.customer.pk]),
            reverse("admin_toggle_active", args=[self.customer.pk]),
        ]
        for url in urls:
            self.assertEqual(self.client.post(url).status_code, 403)


class AuthenticationReturnTests(TestCase):
    def test_login_preserves_local_next_after_invalid_password(self):
        user = get_user_model().objects.create_user("powrot", password="test-pass")
        next_url = "/rezerwacje/nowa/?miejsce=123&mapa=floor%3D-2"
        response = self.client.post(
            reverse("login"),
            {"username": user.username, "password": "zle", "next": next_url},
        )
        self.assertContains(response, 'name="next"')
        self.assertEqual(response.context["next"], next_url)
        response = self.client.post(
            reverse("login"),
            {"username": user.username, "password": "test-pass", "next": next_url},
        )
        self.assertRedirects(response, next_url, fetch_redirect_response=False)

    def test_register_preserves_next_on_error_and_assigns_client_role(self):
        next_url = "/rezerwacje/nowa/?miejsce=123"
        data = {
            "username": "nowe_konto",
            "email": "a@example.com",
            "first_name": "Anna",
            "last_name": "Nowak",
            "password1": "Test-password-123!",
            "password2": "zle",
            "next": next_url,
        }
        response = self.client.post(reverse("register"), data)
        self.assertEqual(response.context["next"], next_url)
        data["password2"] = data["password1"]
        self.assertRedirects(
            self.client.post(reverse("register"), data),
            next_url,
            fetch_redirect_response=False,
        )
        self.assertTrue(
            get_user_model()
            .objects.get(username="nowe_konto")
            .groups.filter(name="Klient")
            .exists()
        )

    def test_external_next_is_rejected_by_login_and_registration(self):
        get_user_model().objects.create_user("powrot", password="test-pass")
        response = self.client.post(
            reverse("login"),
            {
                "username": "powrot",
                "password": "test-pass",
                "next": "https://example.org/",
            },
        )
        self.assertRedirects(response, reverse("my_reservations"))
        self.client.logout()
        response = self.client.get(
            reverse("register"), {"next": "https://example.org/"}
        )
        self.assertEqual(response.context["next"], "")
