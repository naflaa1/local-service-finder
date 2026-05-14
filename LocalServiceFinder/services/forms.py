"""
Services app forms.

ServiceProviderForm – Create / edit a service provider profile.
"""

from django import forms
from .models import ServiceProvider


class ServiceProviderForm(forms.ModelForm):
    """Form for creating or editing a service provider profile."""

    class Meta:
        model = ServiceProvider

        fields = [
            "category",
            "location",
            "description",
            "response_time",
            "price_per_hour",
            "contact_number",
            "availability",
        ]

        widgets = {
            "category": forms.Select(attrs={
                "class": "form-input",
            }),

            "location": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "City or area, e.g. Downtown, Brooklyn",
            }),

            "description": forms.Textarea(attrs={
                "class": "form-input",
                "rows": 4,
                "placeholder": "Describe your skills, experience, and what you offer...",
            }),

            "response_time": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "30 mins, 1 hour, Same day",
            }),

            "price_per_hour": forms.NumberInput(attrs={
                "class": "form-input",
                "placeholder": "e.g. 500",
            }),

            "contact_number": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Enter phone number",
            }),

            "availability": forms.CheckboxInput(),
        }