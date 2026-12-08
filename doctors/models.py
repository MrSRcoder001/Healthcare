"""Doctor model representing medical practitioners in the healthcare system."""

from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Doctor(TimeStampedModel):
    """Doctor record managed by authenticated users."""

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="doctors",
    )
    name = models.CharField(max_length=150)
    specialization = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50, unique=True)
    email = models.EmailField(max_length=255, unique=True)
    phone = models.CharField(max_length=20)
    years_of_experience = models.PositiveIntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Doctor"
        verbose_name_plural = "Doctors"

    def __str__(self) -> str:
        return f"Dr. {self.name} ({self.specialization})"
