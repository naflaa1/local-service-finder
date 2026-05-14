"""
Bookings app models.

Booking – links a customer to a service provider with date & status.
"""
from django.db import models
from django.contrib.auth.models import User
from services.models import ServiceProvider


class Booking(models.Model):

    """A service booking / request made by a customer."""

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Accepted", "Accepted"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    service_provider = models.ForeignKey(
        ServiceProvider,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    name = models.CharField(max_length=255, help_text="Customer name")
    # Address (split for a cleaner checkout UX)
    street = models.CharField(max_length=255, help_text="Street")
    city = models.CharField(max_length=120, help_text="City")
    pincode = models.CharField(max_length=10, help_text="Pincode")

    # Backward-compatible single-field address (auto-generated from street/city/pincode)
    # Kept for compatibility with existing Booking rows.
    address = models.TextField(blank=True, help_text="Customer address")

    date_time = models.DateTimeField(help_text="Requested service date & time")


    special_instructions = models.TextField(blank=True, help_text="Special instructions for the provider")

    PAYMENT_METHOD_CHOICES = [
        ("upi", "UPI Payment"),
        ("netbanking", "Net Banking"),
        ("cash", "Cash after Service"),
    ]
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default="cash",
        help_text="How the customer will pay",
    )

    duration_hours = models.PositiveIntegerField(default=1, help_text="Service duration in hours")
    price_per_hour = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)


    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending",
    )

    # Razorpay payment fields
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    payment_status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("paid", "Paid"),
            ("failed", "Failed"),
        ],
        default="pending",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} → {self.service_provider.user.username} ({self.status})"
