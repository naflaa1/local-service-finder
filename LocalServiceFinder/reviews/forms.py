from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    """Star rating + comment form for reviewing a provider."""

    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "rating": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "min": "1",
                    "max": "5",
                }
            ),
            "comment": forms.Textarea(
                attrs={
                    "class": "form-input",
                    "rows": 4,
                    "placeholder": "Share your experience with this provider…",
                }
            ),
        }
