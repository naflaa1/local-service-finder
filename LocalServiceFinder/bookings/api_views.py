import json
import hmac
import hashlib
from datetime import datetime

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

import razorpay
from .models import Booking
from services.models import ServiceProvider

# Initialize Razorpay client
razorpay_client = None
if settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET:
    razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def _parse_json_body(request):
    try:
        body = request.body.decode("utf-8").strip()
        if not body:
            return {}
        return json.loads(body)
    except json.JSONDecodeError:
        return None


def _serialize_booking(b: Booking):
    return {
        "booking_id": b.id,
        "user_id": b.user_id,
        "provider_id": b.service_provider_id,
        "service_name": b.service_provider.category.name if b.service_provider and b.service_provider.category else "",
        "booking_date": b.date_time.date().isoformat(),
        "booking_time": b.date_time.time().strftime("%H:%M"),
        "location": b.address or "",
        "price": str(b.total_amount),
        "status": b.status,
        "created_at": b.created_at.isoformat(),
        "provider_name": b.service_provider.user.get_full_name() if b.service_provider else "",
    }


@login_required
@require_http_methods(["GET"])
def user_bookings(request):
    q = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()

    bookings = (
        Booking.objects.select_related("service_provider__user", "service_provider__category")
        .filter(user=request.user)
        .order_by("-created_at")
    )

    if q:
        from django.db.models import Q
        bookings = bookings.filter(
            Q(service_provider__user__first_name__icontains=q) |
            Q(service_provider__user__last_name__icontains=q) |
            Q(service_provider__location__icontains=q) |
            Q(service_provider__category__name__icontains=q)
        )

    if status_filter and status_filter != "all":
        bookings = bookings.filter(status=status_filter)

    return JsonResponse({"bookings": [_serialize_booking(b) for b in bookings]})


@login_required
@require_http_methods(["POST"])
def create_booking_api(request):
    data = _parse_json_body(request)
    if data is None:
        return HttpResponseBadRequest("Invalid JSON")

    required = ["provider_id", "name", "street", "city", "pincode", "date_time", "payment_method"]
    missing = [k for k in required if k not in data or data[k] in (None, "")]
    if missing:
        return JsonResponse({"error": f"Missing fields: {', '.join(missing)}"}, status=400)

    provider = get_object_or_404(ServiceProvider, pk=data["provider_id"])
    if provider.user_id == request.user.id:
        return JsonResponse({"error": "You cannot book your own service."}, status=400)

    dt = parse_datetime(data["date_time"])
    if not dt:
        # Allow datetime-local style: "YYYY-MM-DDTHH:MM"
        try:
            dt = datetime.fromisoformat(data["date_time"])
        except Exception:
            dt = None
    if not dt:
        return JsonResponse({"error": "Invalid date_time. Use ISO format."}, status=400)

    booking = Booking(
        user=request.user,
        service_provider=provider,
        name=data["name"],
        street=data["street"],
        city=data["city"],
        pincode=data["pincode"],
        date_time=dt,
        special_instructions=data.get("special_instructions", ""),
        payment_method=data.get("payment_method", "online"),
        duration_hours=int(data.get("duration_hours") or 1),
        status="Pending",
    )
    booking.price_per_hour = provider.price_per_hour
    booking.total_amount = provider.price_per_hour * booking.duration_hours
    booking.address = f"{booking.street}, {booking.city} - {booking.pincode}".strip()

    booking.save()
    return JsonResponse({"booking": _serialize_booking(booking)}, status=201)


@login_required
@require_http_methods(["POST"])
def cancel_booking_api(request, booking_id: int):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    if booking.status != "Pending":
        return JsonResponse({"error": "Only pending bookings can be cancelled."}, status=400)
    booking.status = "Cancelled"
    booking.save()
    return JsonResponse({"booking": _serialize_booking(booking)})


@login_required
@require_http_methods(["POST"])
def update_booking_status_api(request, booking_id: int):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    data = _parse_json_body(request)
    if data is None:
        return HttpResponseBadRequest("Invalid JSON")

    # Only allow customer-side transitions via API? Requirement says update booking status.
    new_status = data.get("status")
    allowed = {"Pending", "Accepted", "Completed", "Cancelled"}
    if new_status not in allowed:
        return JsonResponse({"error": "Invalid status."}, status=400)

    # Business rules: prevent customer from directly setting Accepted/Completed.
    if booking.status in ("Cancelled", "Completed"):
        return JsonResponse({"error": "Cannot update a finished/cancelled booking."}, status=400)
    if new_status in {"Accepted", "Completed"}:
        return JsonResponse({"error": "Provider should update status to Accepted/Completed."}, status=400)

    booking.status = new_status
    booking.save()
    return JsonResponse({"booking": _serialize_booking(booking)})


@login_required
@require_http_methods(["POST"])
def reschedule_booking_api(request, booking_id: int):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    if booking.status not in {"Pending", "Accepted"}:
        return JsonResponse({"error": "Only pending/accepted bookings can be rescheduled."}, status=400)

    data = _parse_json_body(request)
    if data is None:
        return HttpResponseBadRequest("Invalid JSON")

    dt_raw = data.get("date_time")
    if not dt_raw:
        return JsonResponse({"error": "Missing date_time"}, status=400)

    dt = parse_datetime(dt_raw)
    if not dt:
        try:
            dt = datetime.fromisoformat(dt_raw)
        except Exception:
            dt = None
    if not dt:
        return JsonResponse({"error": "Invalid date_time. Use ISO format."}, status=400)

    booking.date_time = dt
    booking.save()
    return JsonResponse({"booking": _serialize_booking(booking)})


@login_required
@require_http_methods(["POST"])
def create_razorpay_order(request):
    """Create a Razorpay order for UPI/Card payment"""
    data = _parse_json_body(request)
    if data is None:
        return HttpResponseBadRequest("Invalid JSON")

    booking_id = data.get("booking_id")
    if not booking_id:
        return JsonResponse({"error": "Missing booking_id"}, status=400)

    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

    if not razorpay_client:
        return JsonResponse({"error": "Payment gateway not configured"}, status=500)

    # Convert amount to paise (Razorpay expects amount in paise)
    amount_in_paise = int(float(booking.total_amount) * 100)

    # Create Razorpay order
    razorpay_order = razorpay_client.order.create({
        "amount": amount_in_paise,
        "currency": "INR",
        "receipt": f"booking_{booking.id}",
        "notes": {
            "booking_id": str(booking.id),
            "customer_name": booking.name,
            "provider": booking.service_provider.user.username if booking.service_provider else ""
        }
    })

    # Store Razorpay order ID in booking
    booking.razorpay_order_id = razorpay_order.get("id")
    booking.payment_status = "pending"
    booking.save()

    return JsonResponse({
        "order_id": razorpay_order.get("id"),
        "amount": amount_in_paise,
        "currency": "INR",
        "key_id": settings.RAZORPAY_KEY_ID,
        "booking_id": booking.id
    })


@login_required
@require_http_methods(["POST"])
def verify_payment(request):
    """Verify payment and update booking status"""
    data = _parse_json_body(request)
    if data is None:
        return HttpResponseBadRequest("Invalid JSON")

    booking_id = data.get("booking_id")
    razorpay_payment_id = data.get("payment_id")
    razorpay_signature = data.get("signature")

    if not all([booking_id, razorpay_payment_id, razorpay_signature]):
        return JsonResponse({"error": "Missing payment details"}, status=400)

    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

    if not razorpay_client:
        return JsonResponse({"error": "Payment gateway not configured"}, status=500)

    # Verify the signature
    try:
        # Create signature verification data
        payload = f"{booking.razorpay_order_id}|{razorpay_payment_id}"
        expected_signature = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()

        if expected_signature != razorpay_signature:
            return JsonResponse({"error": "Invalid signature"}, status=400)

        # Fetch payment details from Razorpay
        payment = razorpay_client.payment.fetch(razorpay_payment_id)

        if payment.get("status") == "captured":
            # Update booking status to Confirmed
            booking.status = "Accepted"
            booking.payment_status = "paid"
            booking.razorpay_payment_id = razorpay_payment_id
            booking.save()

            return JsonResponse({
                "success": True,
                "booking": _serialize_booking(booking),
                "message": "Payment successful! Booking confirmed."
            })
        else:
            return JsonResponse({"error": "Payment not completed"}, status=400)

    except Exception as e:
        return JsonResponse({"error": f"Payment verification failed: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def razorpay_webhook(request):
    """Handle Razorpay webhooks for automatic status updates"""
    if not razorpay_client:
        return JsonResponse({"error": "Payment gateway not configured"}, status=500)

    try:
        # Get the webhook payload
        payload = request.body
        received_signature = request.headers.get("X-Razorpay-Signature", "")

        # Verify webhook signature
        expected_signature = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(expected_signature, received_signature):
            return JsonResponse({"error": "Invalid signature"}, status=400)

        webhook_data = json.loads(payload)
        event = webhook_data.get("event")

        if event == "payment.captured":
            payment = webhook_data.get("payload", {}).get("payment", {}).get("entity", {})
            razorpay_order_id = payment.get("order_id")

            # Find booking by razorpay order ID
            booking = Booking.objects.filter(razorpay_order_id=razorpay_order_id).first()
            if booking:
                booking.status = "Accepted"
                booking.payment_status = "paid"
                booking.razorpay_payment_id = payment.get("id")
                booking.save()

        elif event == "payment.failed":
            payment = webhook_data.get("payload", {}).get("payment", {}).get("entity", {})
            razorpay_order_id = payment.get("order_id")

            booking = Booking.objects.filter(razorpay_order_id=razorpay_order_id).first()
            if booking:
                booking.payment_status = "failed"
                booking.save()

        return JsonResponse({"status": "ok"})

    except Exception as e:
        return JsonResponse({"error": f"Webhook processing failed: {str(e)}"}, status=500)

