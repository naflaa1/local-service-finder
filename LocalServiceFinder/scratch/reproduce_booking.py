import sys
import os
sys.path.append(os.getcwd())
import django
from django.conf import settings
from django.test import Client
from django.urls import reverse

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from services.models import ServiceProvider, ServiceCategory
from bookings.models import Booking

def reproduce():
    # Create test data
    user, _ = User.objects.get_or_create(username='testuser', email='test@example.com')
    user.set_password('password123')
    user.save()

    provider_user, _ = User.objects.get_or_create(username='provider', email='provider@example.com')
    cat, _ = ServiceCategory.objects.get_or_create(name='Electrician')
    provider, _ = ServiceProvider.objects.get_or_create(
        user=provider_user,
        category=cat,
        price_per_hour=800,
        location='Mumbai',
        availability=True
    )

    client = Client()
    client.login(username='testuser', password='password123')

    # Test create_booking GET
    url = reverse('create_booking', kwargs={'provider_id': provider.pk})
    response = client.get(url)
    print(f"GET {url} status: {response.status_code}")
    
    # Test create_booking POST with missing fields
    response = client.post(url, {
        'name': 'Test User',
        'street': 'Test Street',
        # missing city, pincode, date_time, payment_method
    })
    print(f"POST (invalid) status: {response.status_code}")
    if response.status_code == 200:
        print("Form errors:", response.context['form'].errors)

    # Test create_booking POST with valid fields
    import datetime
    now = datetime.datetime.now()
    valid_data = {
        'name': 'Test User',
        'street': 'Test Street',
        'city': 'Mumbai',
        'pincode': '400001',
        'date_time': now.strftime('%Y-%m-%dT%H:%M'),
        'payment_method': 'online',
    }
    response = client.post(url, valid_data)
    print(f"POST (valid) status: {response.status_code}")
    if response.status_code == 302:
        print(f"Redirected to: {response.url}")
        booking = Booking.objects.filter(user=user, service_provider=provider).first()
        if booking:
            print(f"Booking created! ID: {booking.id}, Status: {booking.status}")
        else:
            print("Booking NOT created!")
    else:
        print("Form errors (unexpected):", response.context['form'].errors)

if __name__ == '__main__':
    reproduce()
