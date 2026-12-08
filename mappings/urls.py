"""URL routing for Patient-Doctor mapping endpoints."""

from django.urls import path

from .views import MappingDetailAPIView, MappingListCreateAPIView

urlpatterns = [
    path("", MappingListCreateAPIView.as_view(), name="mapping-list-create"),
    path("<int:pk>/", MappingDetailAPIView.as_view(), name="mapping-detail"),
]
