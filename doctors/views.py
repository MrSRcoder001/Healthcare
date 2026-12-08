"""Class-based views for Doctor CRUD operations."""

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorListCreateAPIView(generics.ListCreateAPIView):
    """
    GET /api/doctors/  - Retrieve all doctors.
    POST /api/doctors/ - Add a new doctor (authenticated users only).
    """

    permission_classes = (IsAuthenticated,)
    serializer_class = DoctorSerializer
    queryset = Doctor.objects.select_related("created_by").all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET /api/doctors/<id>/    - Get details of a specific doctor.
    PUT /api/doctors/<id>/    - Update doctor details.
    PATCH /api/doctors/<id>/  - Partially update doctor details.
    DELETE /api/doctors/<id>/ - Delete a doctor record.
    """

    permission_classes = (IsAuthenticated,)
    serializer_class = DoctorSerializer
    queryset = Doctor.objects.select_related("created_by").all()
