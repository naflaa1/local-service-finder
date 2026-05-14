from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin view for reviews."""

    list_display = ["user", "service_provider", "rating", "created_at"]
    list_filter = ["rating"]
    search_fields = ["user__username", "service_provider__user__username", "comment"]
