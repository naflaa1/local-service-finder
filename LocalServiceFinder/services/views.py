from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from bookings.models import Booking


# Import your models and forms

# Make sure the model name matches (ServiceProvider or Provider)
from .models import ServiceProvider, ServiceCategory
from .forms import ServiceProviderForm

# If you have a Booking model in another app, import it to count completed tasks
# from bookings.models import Booking 

# ---------------- 1. HOME VIEW (Dynamic Counters) ----------------
def home(request):
    """Home page with search, featured providers, and dynamic stats."""
    categories = ServiceCategory.objects.all()

    # Dynamic Statistics Logic
    # Counts all providers marked as available
    total_providers = ServiceProvider.objects.filter(availability=True).count()
    
    # If you have a booking model, use this:
    # tasks_done = Booking.objects.filter(status='completed').count()
    # Otherwise, we use a placeholder or a multiplier for demo purposes:
    tasks_done = 500 
    
    avg_rating = 4.9 # Static or calculated from Review model

    # Fetch featured providers for the homepage
    featured_providers = (
        ServiceProvider.objects.filter(availability=True)
        .select_related("user", "category")
        .annotate(avg_rating=Avg("reviews__rating"))
        .order_by("-created_at")[:6]
    )

    return render(request, "services/home.html", {
        "categories": categories,
        "featured_providers": featured_providers,
        "total_providers": total_providers, # Displays in your "Verified Professionals" section
        "tasks_done": tasks_done,           # Displays in your "Tasks Completed" section
        "avg_rating": avg_rating,
    })


# ---------------- 2. LIST VIEW (Search & Filter) ----------------
def service_list(request):
    """Search and filter through service providers."""
    queryset = ServiceProvider.objects.filter(availability=True).select_related(
        "user", "category"
    ).annotate(avg_rating=Avg("reviews__rating"))

    # Get filter parameters from the URL
    category = request.GET.get("category")
    location = request.GET.get("location")
    sort = request.GET.get("sort", "recommended")

    if category:
        queryset = queryset.filter(category__name__icontains=category)
    if location:
        queryset = queryset.filter(location__icontains=location)

    # Sorting logic
    if sort == "price_low":
        queryset = queryset.order_by("price")
    elif sort == "rating_high":
        queryset = queryset.order_by("-avg_rating")
    else:
        queryset = queryset.order_by("-created_at")

    return render(request, "services/service_list.html", {
        "providers": queryset,
        "categories": ServiceCategory.objects.all(),
        "total": queryset.count(),
        "selected_category": category or "",
        "selected_location": location or "",
        "selected_sort": sort,
    })


# ---------------- 3. DETAIL VIEW ----------------
def service_detail(request, pk):
    """Individual provider profile page."""
    provider = get_object_or_404(
        ServiceProvider.objects.select_related("user", "category"),
        pk=pk
    )
    reviews = provider.reviews.select_related("user").all()
    avg_rating = provider.reviews.aggregate(avg=Avg("rating"))["avg"] or 0

    return render(request, "services/service_detail.html", {
        "provider": provider,
        "reviews": reviews,
        "avg_rating": round(avg_rating, 1),
    })


# ---------------- 4. BECOME PROVIDER (Create) ----------------
@login_required
def become_provider(request):
    """Handle creation of a new provider profile."""
    # Check if user is already a provider
    if hasattr(request.user, "service_provider"):
        messages.info(request, "You already have a provider profile.")
        return redirect("home")

    if request.method == "POST":
        form = ServiceProviderForm(request.POST)
        if form.is_valid():
            provider = form.save(commit=False)
            provider.user = request.user
            provider.save() # Saves Phone, Price, and Response Time to DB
            messages.success(request, "Success! Your provider profile is live.")
            return redirect("home")
    else:
        form = ServiceProviderForm()

    return render(request, "services/become_provider.html", {"form": form})


# ---------------- 5. EDIT PROVIDER (Update) ----------------
@login_required
def edit_provider(request):
    """Update existing provider details."""



    if not hasattr(request.user, "service_provider"):
        return redirect("become_provider")

    provider = request.user.service_provider

    if request.method == "POST":
        form = ServiceProviderForm(request.POST, instance=provider)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("service_detail", pk=provider.pk)
    else:
        form = ServiceProviderForm(instance=provider)

    return render(request, "services/edit_provider.html", {"form": form, "provider": provider})