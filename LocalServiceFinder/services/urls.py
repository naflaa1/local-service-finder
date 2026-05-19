from django.urls import path

from . import views
from .views_provider import provider_dashboard, provider_bookings_dashboard

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.service_list, name="service_list"),
    path("service/<int:pk>/", views.service_detail, name="service_detail"),
    path("become-provider/", views.become_provider, name="become_provider"),
    path("edit-provider/", views.edit_provider, name="edit_provider"),

    # Provider dashboard (bookings)
    path("provider/dashboard/", provider_dashboard, name="provider_dashboard"),
    path(
        "provider/bookings/",
        provider_bookings_dashboard,
        name="provider_bookings_dashboard",
    ),
]

