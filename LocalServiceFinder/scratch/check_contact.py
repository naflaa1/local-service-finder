import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from services.models import ServiceProvider

providers = ServiceProvider.objects.all()[:5]
for p in providers:
    print(f"{p.user.username}: {p.contact_number}")