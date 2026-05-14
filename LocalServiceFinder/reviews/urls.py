from django.urls import path
from . import views

urlpatterns = [
    path("review/<int:provider_id>/", views.create_review, name="create_review"),
]
