"""Custom DRF permissions for resource ownership and access control."""

from rest_framework import permissions


class IsPatientOwner(permissions.BasePermission):
    """Allow access only to the user who created the patient record."""

    message = "You do not have permission to access or modify this patient record."

    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user


class IsMappingOwner(permissions.BasePermission):
    """Allow access only if the authenticated user owns the mapped patient."""

    message = "You do not have permission to access or modify this patient-doctor mapping."

    def has_object_permission(self, request, view, obj):
        return obj.patient.created_by == request.user
