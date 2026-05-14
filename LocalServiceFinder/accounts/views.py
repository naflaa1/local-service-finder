"""
Authentication views: Register, Login, Logout, Profile.

Uses Django's built-in LoginView / LogoutView and custom register / profile views.
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import UserRegistrationForm
from services.models import ServiceProvider


def register(request):
    """Handle user registration."""
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in immediately after registration
            login(request, user)
            messages.success(
                request,
                f"🎉 Account created! Welcome, {user.username}!",
            )
            return redirect("home")
        else:
            messages.error(
                request,
                "Please correct the errors below.",
            )
    else:
        form = UserRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


# Reuse Django's built-in class-based views for login/logout
class CustomLoginView(LoginView):
    """Login view with redirect to home page."""

    template_name = "accounts/login.html"
    redirect_authenticated_user = True  # Don't let logged-in users see login page

    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password.")
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    """Logout – redirect to home page."""

    next_page = "home"


@login_required
def profile(request):
    """Show the logged-in user's profile with stats."""
    user = request.user
    bookings_count = user.bookings.count()
    provider = None
    provider_bookings_count = 0
    try:
        provider = user.service_provider
        provider_bookings_count = provider.bookings.count()
    except ServiceProvider.DoesNotExist:
        pass

    return render(request, "accounts/profile.html", {
        "user": user,
        "bookings_count": bookings_count,
        "provider": provider,
        "provider_bookings_count": provider_bookings_count,
    })
