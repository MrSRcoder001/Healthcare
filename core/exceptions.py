"""Centralized exception handler returning consistent JSON error payloads."""

import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """Format DRF and database exceptions into structured JSON error responses."""
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        return Response(
            {
                "error": "Validation failed.",
                "status_code": status.HTTP_400_BAD_REQUEST,
                "details": detail,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    response = exception_handler(exc, context)

    if response is None:
        if isinstance(exc, IntegrityError):
            logger.warning("Database integrity error: %s", exc)
            return Response(
                {
                    "error": "A record with conflicting unique data already exists.",
                    "status_code": status.HTTP_409_CONFLICT,
                },
                status=status.HTTP_409_CONFLICT,
            )
        return None

    data = response.data
    payload = {"status_code": response.status_code}

    if isinstance(data, dict) and "detail" in data and len(data) == 1:
        payload["error"] = str(data["detail"])
    elif isinstance(data, dict):
        payload["error"] = "Request validation failed."
        payload["details"] = data
    elif isinstance(data, list):
        payload["error"] = "Request validation failed."
        payload["details"] = data
    else:
        payload["error"] = str(data)

    response.data = payload
    return response
