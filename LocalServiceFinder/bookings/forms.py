from django import forms
from .models import Booking


class BookingForm(forms.ModelForm):
    """Form to request a booking with a service provider."""

    class Meta:
        model = Booking

        fields = [
            "name",
            "street",
            "city",
            "pincode",
            "date_time",
            "duration_hours",
            "special_instructions",
            "payment_method",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Your name",
                "required": True,
            }),

            "street": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Street",
                "required": True,
            }),

            "city": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "City",
                "required": True,
            }),

            "pincode": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Pincode",
                "required": True,
            }),

            "date_time": forms.DateTimeInput(attrs={
                "type": "datetime-local",
                "class": "form-input",
                "required": True,
            }),

            "duration_hours": forms.NumberInput(attrs={
                "class": "form-input",
                "min": 1,
                "max": 24,
                "required": True,
            }),

            "special_instructions": forms.Textarea(attrs={
                "class": "form-input",
                "rows": 3,
                "placeholder": "e.g. Bring a long ladder"
            }),

            "payment_method": forms.RadioSelect(attrs={
                "required": True,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.initial.get("payment_method"):
            self.initial["payment_method"] = "upi"
        if not self.initial.get("duration_hours"):
            self.initial["duration_hours"] = 1