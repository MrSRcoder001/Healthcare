"""Class-based views for Patient CRUD operations."""

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from core.permissions import IsPatientOwner

from .models import Patient
from .serializers import PatientSerializer


class PatientListCreateAPIView(generics.ListCreateAPIView):
    """
    GET /api/patients/  - Retrieve all patients created by the authenticated user.
    POST /api/patients/ - Add a new patient (authenticated users only).
    """

    permission_classes = (IsAuthenticated,)
    serializer_class = PatientSerializer

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user).select_related("created_by")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PatientRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET /api/patients/<id>/    - Get details of a specific patient.
    PUT /api/patients/<id>/    - Update patient details.
    PATCH /api/patients/<id>/  - Partially update patient details.
    DELETE /api/patients/<id>/ - Delete a patient record.
    """

    permission_classes = (IsAuthenticated, IsPatientOwner)
    serializer_class = PatientSerializer
    queryset = Patient.objects.select_related("created_by").all()
