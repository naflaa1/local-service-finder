from django.db import models
from django.contrib.auth.models import User


class ServiceCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Service Categories"

    def __str__(self):
        return self.name


class ServiceProvider(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="service_provider",
    )

    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="providers",
    )

    location = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    response_time = models.CharField(
        max_length=100,
        blank=True,
    )

    price_per_hour = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    contact_number = models.CharField(
        max_length=15,
        blank=True,
    )

    availability = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.category}"