from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    MeView,
    StaffOfficerManagementView,
    StaffOfficerDetailView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("me/", MeView.as_view(), name="me"),
    path("officers/", StaffOfficerManagementView.as_view(), name="officer-management"),
    path("officers/<int:pk>/", StaffOfficerDetailView.as_view(), name="officer-detail"),
]