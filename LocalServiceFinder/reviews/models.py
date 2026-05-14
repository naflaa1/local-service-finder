"""
Reviews app models.

Review – a rating + comment left by a user on a service provider.
"""
from django.db import models
from django.contrib.auth.models import User
from services.models import ServiceProvider


class Review(models.Model):
    """Customer review of a service provider (1–5 stars)."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    service_provider = models.ForeignKey(
        ServiceProvider,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.IntegerField(
        choices=[(i, str(i)) for i in range(1, 6)],
        help_text="Rate from 1 (poor) to 5 (excellent)",
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("user", "service_provider")  # one review per provider per user

    def __str__(self):
        return f"{self.user.username} ★{self.rating} → {self.service_provider.user.username}"
