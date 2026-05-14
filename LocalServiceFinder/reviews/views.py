"""Reviews app views – submit a review for a service provider."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from services.models import ServiceProvider
from .models import Review
from .forms import ReviewForm


@login_required
def create_review(request, provider_id):
    """Submit a review/rating for a service provider."""
    provider = get_object_or_404(ServiceProvider, pk=provider_id)

    # Prevent self-reviewing
    if provider.user == request.user:
        messages.error(request, "You cannot review your own profile.")
        return redirect("service_detail", pk=provider_id)

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            # Prevent duplicate reviews
            if Review.objects.filter(
                user=request.user, service_provider=provider
            ).exists():
                messages.warning(
                    request,
                    "You have already reviewed this provider.",
                )
            else:
                review = form.save(commit=False)
                review.user = request.user
                review.service_provider = provider
                review.save()
                messages.success(request, "🌟 Review submitted — thank you!")
                return redirect("service_detail", pk=provider_id)
    else:
        form = ReviewForm()

    return render(request, "reviews/review_form.html", {
        "form": form,
        "provider": provider,
    })
