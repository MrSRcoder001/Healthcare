"""Reusable field validators shared across domain serializers."""

import re

from rest_framework import serializers

PHONE_REGEX = re.compile(r"^\+?[\d\s\-()]{7,20}$")


def validate_phone_number(value: str) -> str:
    """Validate and normalize a phone number string."""
    cleaned = value.strip()
    if not PHONE_REGEX.match(cleaned):
        raise serializers.ValidationError(
            "Enter a valid phone number (7 to 20 characters; digits, spaces, +, -, parentheses)."
        )
    return cleaned


def validate_non_empty_name(value: str, label: str = "Name") -> str:
    """Ensure a name string has at least 2 non-whitespace characters."""
    cleaned = value.strip()
    if len(cleaned) < 2:
        raise serializers.ValidationError(f"{label} must be at least 2 characters long.")
    return cleaned
