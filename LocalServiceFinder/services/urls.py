from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.service_list, name="service_list"),
    path("service/<int:pk>/", views.service_detail, name="service_detail"),
    path("become-provider/", views.become_provider, name="become_provider"),
    path("edit-provider/", views.edit_provider, name="edit_provider"),
]
