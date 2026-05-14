from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Admin view for bookings."""

    list_display = [
        "user",
        "service_provider",
        "date_time",
        "status",
        "payment_method",
        "total_amount",
        "created_at",
        "name",
    ]

    list_filter = ["status", "payment_method", "date_time"]

    search_fields = ["user__username", "service_provider__user__username"]
