"""URL routing for authentication endpoints."""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import CurrentUserAPIView, LoginAPIView, RegisterAPIView

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="auth-register"),
    path("login/", LoginAPIView.as_view(), name="auth-login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("me/", CurrentUserAPIView.as_view(), name="auth-me"),
]
