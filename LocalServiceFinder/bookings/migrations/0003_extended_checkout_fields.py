from django.db import migrations, models
import django.db.models.deletion
from decimal import Decimal


class Migration(migrations.Migration):
    dependencies = [
        ("services", "0001_initial"),
        ("bookings", "0002_remove_booking_date_booking_address_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="booking",
            name="city",
            field=models.CharField(default="", max_length=120, help_text="City"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="booking",
            name="duration_hours",
            field=models.PositiveIntegerField(default=1, help_text="Service duration in hours"),
        ),
        migrations.AddField(
            model_name="booking",
            name="payment_method",
            field=models.CharField(
                choices=[
                    ("online", "Pay Online"),
                    ("cash", "Cash after Service"),
                ],
                default="online",
                help_text="How the customer will pay",
                max_length=10,
            ),
        ),
        migrations.AddField(
            model_name="booking",
            name="pincode",
            field=models.CharField(default="", max_length=10, help_text="Pincode"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="booking",
            name="price_per_hour",
            field=models.DecimalField(default=0, decimal_places=2, max_digits=10),
        ),
        migrations.AddField(
            model_name="booking",
            name="special_instructions",
            field=models.TextField(blank=True, default="", help_text="Special instructions for the provider"),
        ),
        migrations.AddField(
            model_name="booking",
            name="street",
            field=models.CharField(default="", max_length=255, help_text="Street"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="booking",
            name="total_amount",
            field=models.DecimalField(default=0, decimal_places=2, max_digits=12),
        ),
    ]

