from django.contrib.auth import views as auth_views
from django.urls import path

from . import map_views, reservation_views, views

urlpatterns = [
    path("", views.home, name="home"),
    path("mapa/", map_views.cemetery_map, name="map"),
    path("api/miejsca/", map_views.places, name="places"),
    path("api/miejsca/<int:pk>/", map_views.place_detail, name="place_detail"),
    path(
        "rezerwacje/nowa/",
        reservation_views.reservation_create,
        name="reservation_create",
    ),
    path("api/rezerwacje/", reservation_views.reservations_api, name="reservations"),
    path(
        "moje-rezerwacje/",
        reservation_views.my_reservations,
        name="my_reservations",
    ),
    path(
        "moje-rezerwacje/<int:pk>/anuluj/",
        reservation_views.reservation_cancel,
        name="reservation_cancel",
    ),
    path(
        "rezerwacje/<int:pk>/anuluj/",
        reservation_views.reservation_cancel,
        name="reservation_cancel_legacy",
    ),
    path(
        "logowanie/",
        auth_views.LoginView.as_view(
            template_name="cemetery/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("rejestracja/", views.register, name="register"),
    path(
        "wylogowanie/",
        auth_views.LogoutView.as_view(next_page="home"),
        name="logout",
    ),
    path(
        "panel/rezerwacje/",
        reservation_views.manager_reservations,
        name="manager_reservations",
    ),
    path(
        "panel/rezerwacje/nowa/",
        reservation_views.manager_reservation_create,
        name="manager_reservation_create",
    ),
    path(
        "panel/rezerwacje/<int:pk>/edytuj/",
        reservation_views.manager_reservation_edit,
        name="manager_reservation_edit",
    ),
    path(
        "panel/rezerwacje/<int:pk>/usun/",
        reservation_views.manager_reservation_delete,
        name="manager_reservation_delete",
    ),
    path(
        "panel/miejsca/<int:pk>/zajete/",
        reservation_views.place_mark_occupied,
        name="place_mark_occupied",
    ),
    path(
        "panel/uzytkownicy/",
        views.admin_users,
        name="admin_users",
    ),
    path(
        "panel/uzytkownicy/<int:user_id>/rola/",
        views.admin_change_role,
        name="admin_change_role",
    ),
    path(
        "panel/uzytkownicy/<int:user_id>/aktywnosc/",
        views.admin_toggle_active,
        name="admin_toggle_active",
    ),
]