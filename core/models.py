"""Abstract base models shared across domain apps."""

from django.db import models


class TimeStampedModel(models.Model):
    """Provides automatic created_at and updated_at audit timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
