from django.contrib import admin
from .models import ServiceCategory, ServiceProvider


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    """Admin view for service categories."""

    list_display = ["name", "created_at"]
    search_fields = ["name"]


@admin.register(ServiceProvider)
class ServiceProviderAdmin(admin.ModelAdmin):
    """Admin view for service providers."""

    list_display = ["user", "category", "location", "availability", "created_at"]
    list_filter = ["category", "availability"]
    search_fields = ["user__username", "user__first_name", "user__last_name", "location"]
