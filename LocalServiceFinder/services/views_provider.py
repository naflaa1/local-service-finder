from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from bookings.models import Booking


@login_required
def provider_dashboard(request):

    # Provider access check
    if not hasattr(request.user, "service_provider"):
        return redirect("become_provider")

    provider = request.user.service_provider

    # BOOKINGS QUERY
    bookings_qs = (
        Booking.objects
        .filter(service_provider=provider)
        .select_related("service_provider")
        .order_by("-date_time")
    )

    # STATS
    total_bookings = bookings_qs.count()

    pending_count = bookings_qs.filter(
        status__in=["Pending", "Accepted"]
    ).count()

    completed_count = bookings_qs.filter(
        status="Completed"
    ).count()

    cancelled_count = bookings_qs.filter(
        status="Cancelled"
    ).count()

    # SERVICES
    active_services = []

    if provider.category:
        active_services.append({
            "title": "Default Service",
            "category": provider.category.name,
            "price": provider.price_per_hour,
        })

    # RECENT BOOKINGS
    recent_bookings = []

    for b in bookings_qs[:10]:

        recent_bookings.append({
            "customer_name": b.name,
            "service_title": (
                provider.category.name
                if provider.category else "Service"
            ),
            "scheduled": b.date_time.strftime("%b %d, %Y %I:%M %p"),
            "address": getattr(b, "address", ""),
            "total_price": b.total_amount,
            "status": b.status,

        })

    context = {
        "total_services": len(active_services),
        "total_bookings": total_bookings,
        "pending_count": pending_count,
        "completed_count": completed_count,
        "cancelled_count": cancelled_count,
        "active_services": active_services,
        "bookings": recent_bookings,
    }

    return render(
        request,
        "services/provider_dashboard.html",
        context,
    )


@login_required
def provider_bookings_dashboard(request):

    if not hasattr(request.user, "service_provider"):
        return redirect("become_provider")

    provider = request.user.service_provider

    bookings_qs = (
        Booking.objects
        .filter(service_provider=provider)
        .order_by("-date_time")
    )

    bookings = []

    for b in bookings_qs:

        bookings.append({
            "customer_name": b.name,
            "service_title": (
                provider.category.name
                if provider.category else "Service"
            ),
            "scheduled": b.date_time.strftime("%b %d, %Y %I:%M %p"),
            "total_price": b.total_amount,
            "status": b.status,
        })

    context = {
        "bookings": bookings,
    }

    return render(
        request,
        "services/provider_bookings_dashboard.html",
        context,
    )