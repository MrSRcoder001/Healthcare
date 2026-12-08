"""Patient model representing healthcare patient records owned by a user."""

from datetime import date

from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Patient(TimeStampedModel):
    """Patient record created and managed by an authenticated user."""

    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="patients",
    )
    name = models.CharField(max_length=150)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=20, choices=Gender.choices)
    phone = models.CharField(max_length=20)
    email = models.EmailField(max_length=255, blank=True, null=True)
    address = models.TextField(blank=True, default="")
    medical_history = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Patient"
        verbose_name_plural = "Patients"

    @property
    def age(self) -> int:
        """Calculate age in full years from date_of_birth."""
        today = date.today()
        years = today.year - self.date_of_birth.year
        if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
            years -= 1
        return years

    def __str__(self) -> str:
        return f"{self.name} (ID: {self.pk})"
