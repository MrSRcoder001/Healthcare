"""Model representing the many-to-many assignment between Patients and Doctors."""

from django.conf import settings
from django.db import models

from core.models import TimeStampedModel
from doctors.models import Doctor
from patients.models import Patient


class PatientDoctorMapping(TimeStampedModel):
    """Links a Patient to an assigned Doctor with optional clinical notes."""

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="doctor_mappings",
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name="patient_mappings",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_mappings",
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Patient-Doctor Mapping"
        verbose_name_plural = "Patient-Doctor Mappings"
        constraints = [
            models.UniqueConstraint(
                fields=["patient", "doctor"],
                name="unique_patient_doctor_mapping",
            )
        ]

    def __str__(self) -> str:
        return f"{self.patient.name} -> Dr. {self.doctor.name}"
