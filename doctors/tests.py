"""Tests for Doctor CRUD APIs and validation."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from doctors.models import Doctor

User = get_user_model()


class DoctorAPITests(APITestCase):
    """Test suite for /api/doctors/ endpoints."""

    def setUp(self):
        self.user = User.objects.create_user(
            email="staff@example.com",
            name="Staff User",
            password="StrongPassword!123",
        )
        self.other_user = User.objects.create_user(
            email="viewer@example.com",
            name="Viewer User",
            password="StrongPassword!123",
        )
        self.list_create_url = reverse("doctor-list-create")
        self.valid_payload = {
            "name": "Sarah Connor",
            "specialization": "Cardiology",
            "license_number": "MD-100234",
            "email": "sarah.connor@hospital.org",
            "phone": "+1-555-777-8899",
            "years_of_experience": 12,
            "consultation_fee": "150.00",
        }

    def test_unauthenticated_rejected(self):
        self.assertEqual(self.client.get(self.list_create_url).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_list_retrieve_update_delete_doctor(self):
        self.client.force_authenticate(user=self.user)
        create_resp = self.client.post(self.list_create_url, self.valid_payload, format="json")
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        doctor_id = create_resp.data["id"]

        # Another authenticated user can retrieve all doctors
        self.client.force_authenticate(user=self.other_user)
        list_resp = self.client.get(self.list_create_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data), 1)

        detail_url = reverse("doctor-detail", kwargs={"pk": doctor_id})
        get_resp = self.client.get(detail_url)
        self.assertEqual(get_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(get_resp.data["specialization"], "Cardiology")

        put_resp = self.client.put(
            detail_url,
            {**self.valid_payload, "specialization": "Interventional Cardiology", "years_of_experience": 14},
            format="json",
        )
        self.assertEqual(put_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(put_resp.data["specialization"], "Interventional Cardiology")

        del_resp = self.client.delete(detail_url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Doctor.objects.filter(pk=doctor_id).exists())

    def test_duplicate_license_number_rejected(self):
        self.client.force_authenticate(user=self.user)
        self.client.post(self.list_create_url, self.valid_payload, format="json")

        dup_payload = {
            **self.valid_payload,
            "email": "another@hospital.org",
            "license_number": "md-100234",
        }
        response = self.client.post(self.list_create_url, dup_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("license_number", response.data["details"])
