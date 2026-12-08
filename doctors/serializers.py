"""Serializers and validation logic for Doctor records."""

from decimal import Decimal

from rest_framework import serializers

from core.validators import validate_non_empty_name, validate_phone_number

from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    """Serializer for creating, reading, and updating Doctor records."""

    created_by = serializers.ReadOnlyField(source="created_by.id")

    class Meta:
        model = Doctor
        fields = (
            "id",
            "created_by",
            "name",
            "specialization",
            "license_number",
            "email",
            "phone",
            "years_of_experience",
            "consultation_fee",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value: str) -> str:
        return validate_non_empty_name(value, label="Doctor name")

    def validate_specialization(self, value: str) -> str:
        return validate_non_empty_name(value, label="Specialization")

    def validate_license_number(self, value: str) -> str:
        cleaned = value.strip().upper()
        if len(cleaned) < 3:
            raise serializers.ValidationError("License number must be at least 3 characters long.")
        qs = Doctor.objects.filter(license_number__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A doctor with this license number already exists.")
        return cleaned

    def validate_email(self, value: str) -> str:
        cleaned = value.strip().lower()
        qs = Doctor.objects.filter(email__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A doctor with this email already exists.")
        return cleaned

    def validate_phone(self, value: str) -> str:
        return validate_phone_number(value)

    def validate_years_of_experience(self, value: int) -> int:
        if value > 80:
            raise serializers.ValidationError("Years of experience cannot exceed 80.")
        return value

    def validate_consultation_fee(self, value: Decimal) -> Decimal:
        if value < Decimal("0.00"):
            raise serializers.ValidationError("Consultation fee cannot be negative.")
        return value
