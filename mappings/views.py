"""Class-based views for Patient-Doctor mapping operations."""

from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from patients.models import Patient

from .models import PatientDoctorMapping
from .serializers import AssignedDoctorMappingSerializer, PatientDoctorMappingSerializer


class MappingListCreateAPIView(generics.ListCreateAPIView):
    """
    GET /api/mappings/  - Retrieve all patient-doctor mappings for the user's patients.
    POST /api/mappings/ - Assign a doctor to a patient.
    """

    permission_classes = (IsAuthenticated,)
    serializer_class = PatientDoctorMappingSerializer

    def get_queryset(self):
        return (
            PatientDoctorMapping.objects.select_related("patient", "doctor", "assigned_by")
            .filter(patient__created_by=self.request.user)
        )

    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)


class MappingDetailAPIView(APIView):
    """
    GET /api/mappings/<patient_id>/ - Get all doctors assigned to a specific patient.
    DELETE /api/mappings/<id>/      - Remove a doctor from a patient by mapping ID.
    """

    permission_classes = (IsAuthenticated,)

    def get(self, request, pk: int, *args, **kwargs):
        patient = get_object_or_404(Patient, pk=pk)
        if patient.created_by != request.user:
            raise PermissionDenied("You do not have permission to view mappings for this patient.")

        mappings = (
            PatientDoctorMapping.objects.select_related("doctor")
            .filter(patient=patient)
            .order_by("-created_at")
        )
        serializer = AssignedDoctorMappingSerializer(mappings, many=True)
        return Response(
            {
                "patient_id": patient.id,
                "patient_name": patient.name,
                "assigned_doctors": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request, pk: int, *args, **kwargs):
        mapping = get_object_or_404(
            PatientDoctorMapping.objects.select_related("patient"),
            pk=pk,
        )
        if mapping.patient.created_by != request.user:
            raise PermissionDenied("You do not have permission to remove this mapping.")

        mapping.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
