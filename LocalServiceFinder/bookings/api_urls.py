from django.urls import path
from . import api_views

urlpatterns = [
    path("", api_views.user_bookings, name="api_user_bookings"),
    path("create/", api_views.create_booking_api, name="api_create_booking"),
    path("<int:booking_id>/cancel/", api_views.cancel_booking_api, name="api_cancel_booking"),
    path("<int:booking_id>/status/", api_views.update_booking_status_api, name="api_update_booking_status"),
    path("<int:booking_id>/reschedule/", api_views.reschedule_booking_api, name="api_reschedule_booking"),
    path("create-order/", api_views.create_razorpay_order, name="api_create_razorpay_order"),
    path("verify-payment/", api_views.verify_payment, name="api_verify_payment"),
    path("webhook/", api_views.razorpay_webhook, name="api_razorpay_webhook"),
]

