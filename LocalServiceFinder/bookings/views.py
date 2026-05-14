from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from services.models import ServiceProvider
from .models import Booking
from .forms import BookingForm


@login_required
def create_booking(request, provider_id):
    provider = get_object_or_404(ServiceProvider, pk=provider_id)

    if provider.user == request.user:
        messages.error(request, "You cannot book your own service.")
        return redirect("service_detail", pk=provider_id)

    if request.method == "POST":
        form = BookingForm(request.POST)

        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.service_provider = provider

            # Use the provider's actual price_per_hour
            # If it's 0, we use the fallback based on category to match the UI
            price = provider.price_per_hour
            if not price or price == 0:
                cat_name = provider.category.name if provider.category else ""
                fallback_prices = {
                    "Electrician": 800,
                    "Plumber": 500,
                    "Tutor": 400,
                    "Carpenter": 600,
                    "Painter": 500,
                    "Cleaner": 300,
                }
                price = fallback_prices.get(cat_name, 0)

            booking.price_per_hour = price
            booking.total_amount = booking.price_per_hour * (booking.duration_hours or 1)
            booking.address = f"{booking.street}, {booking.city}, {booking.pincode}"
            booking.payment_status = "pending"

            # Check payment method
            payment_method = form.cleaned_data.get("payment_method")
            is_online_payment = payment_method in ["upi", "netbanking"]

            if is_online_payment:
                # Save booking with pending status, payment will be processed via frontend
                booking.status = "Pending"
                booking.save()

                # Return JSON for frontend to handle payment
                from django.http import JsonResponse

                return JsonResponse({
                    "success": True,
                    "booking_id": booking.id,
                    "payment_method": payment_method,
                    "amount": str(booking.total_amount),
                    "need_payment": True,
                    "provider_name": provider.user.get_full_name() or provider.user.username,
                    "service_name": provider.category.name if provider.category else "Service"
                })
            else:
                # Cash on delivery - save booking and redirect to success
                booking.status = "Pending"
                booking.save()

                from django.http import JsonResponse
                return JsonResponse({
                    "success": True,
                    "booking_id": booking.id,
                    "need_payment": False
                })

    else:
        form = BookingForm()

    return render(request, "bookings/checkout_booking.html", {
        "form": form,
        "provider": provider,
        "banks_json": '[{"code":"SBI","name":"State Bank of India"},{"code":"HDFC","name":"HDFC Bank"},{"code":"ICICI","name":"ICICI Bank"},{"code":"AXIS","name":"Axis Bank"},{"code":"KOTAK","name":"Kotak Mahindra"},{"code":"PNB","name":"Punjab National Bank"},{"code":"BOB","name":"Bank of Baroda"},{"code":"YES","name":"Yes Bank"},{"code":"IDIB","name":"Indian Bank"},{"code":"UNION","name":"Union Bank of India"},{"code":"CANARA","name":"Canara Bank"},{"code":"SYND","name":"Syndicate Bank"}]',
    })


@login_required
def my_bookings(request):
    q = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()

    bookings = Booking.objects.filter(user=request.user).select_related(
        "service_provider__user", "service_provider__category"
    )

    if q:
        bookings = bookings.filter(
            Q(service_provider__user__first_name__icontains=q) |
            Q(service_provider__user__last_name__icontains=q) |
            Q(service_provider__location__icontains=q) |
            Q(service_provider__category__name__icontains=q)
        )

    if status_filter and status_filter != "all":
        bookings = bookings.filter(status=status_filter)

    upcoming_bookings = bookings.filter(status__in=["Pending", "Accepted"]).order_by("date_time")
    completed_bookings = bookings.filter(status="Completed").order_by("-date_time")
    cancelled_bookings = bookings.filter(status="Cancelled").order_by("-date_time")

    status_options = [
        {"value": "all", "label": "All Statuses"},
        {"value": "Pending", "label": "Pending"},
        {"value": "Accepted", "label": "Accepted"},
        {"value": "Completed", "label": "Completed"},
        {"value": "Cancelled", "label": "Cancelled"},
    ]

    return render(request, "bookings/my_bookings.html", {
        "upcoming_bookings": upcoming_bookings,
        "completed_bookings": completed_bookings,
        "cancelled_bookings": cancelled_bookings,
        "q": q,
        "status": status_filter,
        "status_options": status_options,
    })


@login_required
def provider_bookings(request):
    try:
        provider = request.user.service_provider
    except:
        return redirect("home")

    bookings = Booking.objects.filter(service_provider=provider)

    return render(request, "bookings/provider_bookings.html", {
        "bookings": bookings
    })


@login_required
def update_booking_status(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)

    if booking.service_provider.user != request.user:
        return redirect("provider_bookings")

    action = request.POST.get("action")

    if action == "accept":
        booking.status = "Accepted"
    elif action == "reject":
        booking.status = "Cancelled"
    elif action == "complete":
        booking.status = "Completed"

    booking.save()
    return redirect("provider_bookings")


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

    if booking.status == "Pending":
        booking.status = "Cancelled"
        booking.save()

    return redirect("my_bookings")


@login_required
def booking_success(request):
    booking_id = request.GET.get('id')
    if not booking_id:
        return redirect("my_bookings")

    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

    return render(request, "bookings/booking_success.html", {
        "booking": booking,
    })