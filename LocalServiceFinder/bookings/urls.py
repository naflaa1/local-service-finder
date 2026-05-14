from django.urls import path, include
from . import views


urlpatterns = [
    # ---------------- BOOKINGS CORE ----------------
    path("book/new/<int:provider_id>/", views.create_booking, name="create_booking"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/provider/", views.provider_bookings, name="provider_bookings"),

    path(
        "booking/<int:booking_id>/status/",
        views.update_booking_status,
        name="update_booking_status"
    ),

    path(
        "booking/<int:booking_id>/cancel/",
        views.cancel_booking,
        name="cancel_booking"
    ),

    path("booking/success/", views.booking_success, name="booking_success"),

    # ---------------- API ----------------
    path("api/bookings/", include("bookings.api_urls")),
]