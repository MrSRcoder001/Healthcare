"""Serializers for Patient-Doctor mapping creation and retrieval."""

from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from doctors.serializers import DoctorSerializer

from .models import PatientDoctorMapping


class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    """Serializer for creating and listing patient-doctor mappings."""

    patient_name = serializers.ReadOnlyField(source="patient.name")
    doctor_details = DoctorSerializer(source="doctor", read_only=True)
    assigned_by = serializers.ReadOnlyField(source="assigned_by.id")

    class Meta:
        model = PatientDoctorMapping
        fields = (
            "id",
            "patient",
            "patient_name",
            "doctor",
            "doctor_details",
            "assigned_by",
            "notes",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "patient_name", "doctor_details", "assigned_by", "created_at", "updated_at")
        # Disable DRF's auto-generated UniqueTogetherValidator to handle custom clean message
        validators = []

    def validate(self, attrs):
        request = self.context.get("request")
        patient = attrs.get("patient")
        doctor = attrs.get("doctor")

        if request and patient and patient.created_by != request.user:
            raise PermissionDenied("You can only assign doctors to patients you created.")

        if patient and doctor and PatientDoctorMapping.objects.filter(patient=patient, doctor=doctor).exists():
            raise serializers.ValidationError(
                {"non_field_errors": ["This doctor is already assigned to the specified patient."]}
            )

        return attrs


class AssignedDoctorMappingSerializer(serializers.ModelSerializer):
    """Serializer representing a doctor assigned to a specific patient."""

    mapping_id = serializers.ReadOnlyField(source="id")
    doctor = DoctorSerializer(read_only=True)
    assigned_at = serializers.ReadOnlyField(source="created_at")

    class Meta:
        model = PatientDoctorMapping
        fields = ("mapping_id", "doctor", "notes", "assigned_at")
        read_only_fields = fields
