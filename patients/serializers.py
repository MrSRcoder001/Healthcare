"""Serializers and validation logic for Patient records."""

from datetime import date

from rest_framework import serializers

from core.validators import validate_non_empty_name, validate_phone_number

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    """Serializer for creating, reading, and updating Patient records."""

    created_by = serializers.ReadOnlyField(source="created_by.id")
    created_by_email = serializers.ReadOnlyField(source="created_by.email")
    age = serializers.ReadOnlyField()

    class Meta:
        model = Patient
        fields = (
            "id",
            "created_by",
            "created_by_email",
            "name",
            "date_of_birth",
            "age",
            "gender",
            "phone",
            "email",
            "address",
            "medical_history",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_by_email", "age", "created_at", "updated_at")

    def to_internal_value(self, data):
        # Allow case-insensitive gender input (e.g., "Male" -> "male")
        if isinstance(data, dict) and isinstance(data.get("gender"), str):
            data = data.copy()
            data["gender"] = data["gender"].strip().lower()
        return super().to_internal_value(data)

    def validate_name(self, value: str) -> str:
        return validate_non_empty_name(value, label="Patient name")

    def validate_date_of_birth(self, value: date) -> date:
        today = date.today()
        if value > today:
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        if today.year - value.year > 150:
            raise serializers.ValidationError("Date of birth is unrealistically old.")
        return value

    def validate_phone(self, value: str) -> str:
        return validate_phone_number(value)

    def validate_email(self, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip().lower()
        return cleaned or None
