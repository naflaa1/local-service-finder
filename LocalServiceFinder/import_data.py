import os
import django
import csv

# 1. Setup Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# 2. Imports
from django.contrib.auth.models import User
try:
    from bookings.models import ServiceProvider, ServiceCategory
except ImportError:
    from services.models import ServiceProvider, ServiceCategory

def run_import():
    csv_file = 'providers_data.csv'
    
    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} not found!")
        return

    print("--- Starting Data Import ---")

    try:
        with open(csv_file, mode='r', encoding='utf-8-sig') as file:
            # We use a regular reader instead of DictReader to avoid 'username' key errors
            reader = csv.reader(file)
            
            # Skip the header row
            header = next(reader)
            print(f"Skipping Header: {header}")

            count = 0
            for row in reader:
                # row[0] = username, row[1] = category, row[2] = location, etc.
                if len(row) < 5:
                    continue # Skip empty or broken lines

                username_val = row[0].strip().lower()
                category_val = row[1].strip()
                location_val = row[2].strip()
                desc_val = row[3].strip()
                avail_val = row[4].strip().lower() == 'true'

                # Generate a sample contact number (random 10-digit number)
                import random
                contact_num = f"+91 9{random.randint(00000000, 99999999):08d}"

                # Get/Create User
                user, _ = User.objects.get_or_create(
                    username=username_val,
                    defaults={'first_name': username_val.capitalize()}
                )

                # Get/Create Category
                category, _ = ServiceCategory.objects.get_or_create(name=category_val)

                # Update or Create Provider
                ServiceProvider.objects.update_or_create(
                    user=user,
                    defaults={
                        'category': category,
                        'location': location_val,
                        'description': desc_val,
                        'availability': avail_val,
                        'contact_number': contact_num
                    }
                )
                
                count += 1
                print(f"{count}. Processed: {username_val}")

        print(f"\n✅ SUCCESS: {count} providers updated in database.")

    except Exception as e:
        print(f"❌ Critical Error: {e}")

if __name__ == "__main__":
    run_import()