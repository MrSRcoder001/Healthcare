"""Tests for Patient-Doctor mapping APIs."""

from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from doctors.models import Doctor
from mappings.models import PatientDoctorMapping
from patients.models import Patient

User = get_user_model()


class MappingAPITests(APITestCase):
    """Test suite for /api/mappings/ endpoints."""

    def setUp(self):
        self.user_a = User.objects.create_user(
            email="usera@example.com",
            name="User A",
            password="StrongPassword!123",
        )
        self.user_b = User.objects.create_user(
            email="userb@example.com",
            name="User B",
            password="StrongPassword!123",
        )
        self.patient_a = Patient.objects.create(
            created_by=self.user_a,
            name="Patient Alpha",
            date_of_birth=date(1988, 6, 12),
            gender="male",
            phone="+15550001111",
        )
        self.patient_b = Patient.objects.create(
            created_by=self.user_b,
            name="Patient Beta",
            date_of_birth=date(1991, 9, 5),
            gender="female",
            phone="+15550002222",
        )
        self.doctor_1 = Doctor.objects.create(
            created_by=self.user_a,
            name="Dr. House",
            specialization="Diagnostics",
            license_number="MD-9001",
            email="house@hospital.org",
            phone="+15559990001",
            years_of_experience=20,
            consultation_fee="250.00",
        )
        self.doctor_2 = Doctor.objects.create(
            created_by=self.user_a,
            name="Dr. Wilson",
            specialization="Oncology",
            license_number="MD-9002",
            email="wilson@hospital.org",
            phone="+15559990002",
            years_of_experience=15,
            consultation_fee="200.00",
        )
        self.list_create_url = reverse("mapping-list-create")

    def test_assign_list_get_by_patient_and_delete_mapping(self):
        self.client.force_authenticate(user=self.user_a)

        # Assign doctor 1 to patient A
        create_resp = self.client.post(
            self.list_create_url,
            {"patient": self.patient_a.id, "doctor": self.doctor_1.id, "notes": "Initial consult"},
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        mapping_id = create_resp.data["id"]

        # Duplicate assignment rejected
        dup_resp = self.client.post(
            self.list_create_url,
            {"patient": self.patient_a.id, "doctor": self.doctor_1.id},
            format="json",
        )
        self.assertEqual(dup_resp.status_code, status.HTTP_400_BAD_REQUEST)

        # Assign doctor 2 as well
        self.client.post(
            self.list_create_url,
            {"patient": self.patient_a.id, "doctor": self.doctor_2.id},
            format="json",
        )

        # List all mappings for user A
        list_resp = self.client.get(self.list_create_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data), 2)

        # GET /api/mappings/<patient_id>/
        patient_mappings_url = reverse("mapping-detail", kwargs={"pk": self.patient_a.id})
        by_patient_resp = self.client.get(patient_mappings_url)
        self.assertEqual(by_patient_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(by_patient_resp.data["patient_id"], self.patient_a.id)
        self.assertEqual(len(by_patient_resp.data["assigned_doctors"]), 2)

        # DELETE /api/mappings/<mapping_id>/
        delete_url = reverse("mapping-detail", kwargs={"pk": mapping_id})
        del_resp = self.client.delete(delete_url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(PatientDoctorMapping.objects.filter(pk=mapping_id).exists())

    def test_cannot_assign_view_or_delete_other_users_patient_mapping(self):
        mapping_b = PatientDoctorMapping.objects.create(
            patient=self.patient_b,
            doctor=self.doctor_1,
            assigned_by=self.user_b,
        )
        self.client.force_authenticate(user=self.user_a)

        # Cannot assign doctor to user B's patient
        assign_resp = self.client.post(
            self.list_create_url,
            {"patient": self.patient_b.id, "doctor": self.doctor_2.id},
            format="json",
        )
        self.assertEqual(assign_resp.status_code, status.HTTP_403_FORBIDDEN)

        # Cannot view user B's patient mappings
        view_url = reverse("mapping-detail", kwargs={"pk": self.patient_b.id})
        self.assertEqual(self.client.get(view_url).status_code, status.HTTP_403_FORBIDDEN)

        # Cannot delete user B's mapping
        del_url = reverse("mapping-detail", kwargs={"pk": mapping_b.id})
        self.assertEqual(self.client.delete(del_url).status_code, status.HTTP_403_FORBIDDEN)
