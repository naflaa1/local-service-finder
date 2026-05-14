"""Custom User admin configuration."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User


# Unregister the default User admin so we can register our own
admin.site.unregister(User)


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    """Extended UserAdmin showing provider status."""

    list_display = [
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "date_joined",
    ]
    list_filter = BaseUserAdmin.list_filter + ("date_joined",)
    search_fields = ["username", "first_name", "last_name", "email"]
    ordering = ["-date_joined"]

