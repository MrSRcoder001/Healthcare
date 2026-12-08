"""Tests for Patient CRUD APIs, validation, and ownership permissions."""

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from patients.models import Patient

User = get_user_model()


class PatientAPITests(APITestCase):
    """Test suite for /api/patients/ endpoints."""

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
        self.list_create_url = reverse("patient-list-create")
        self.valid_payload = {
            "name": "John Doe",
            "date_of_birth": "1990-05-15",
            "gender": "Male",
            "phone": "+1-555-010-9988",
            "email": "john.doe@example.com",
            "address": "123 Health Ave, Springfield",
            "medical_history": "Mild seasonal allergies",
        }

    def test_unauthenticated_access_rejected(self):
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_and_list_own_patients_only(self):
        Patient.objects.create(
            created_by=self.user_b,
            name="Other User Patient",
            date_of_birth=date(1985, 1, 1),
            gender="female",
            phone="+15551112222",
        )
        self.client.force_authenticate(user=self.user_a)

        create_resp = self.client.post(self.list_create_url, self.valid_payload, format="json")
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data["created_by"], self.user_a.id)
        self.assertEqual(create_resp.data["gender"], "male")

        list_resp = self.client.get(self.list_create_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data), 1)
        self.assertEqual(list_resp.data[0]["name"], "John Doe")

    def test_retrieve_update_delete_own_patient(self):
        patient = Patient.objects.create(
            created_by=self.user_a,
            name="Jane Roe",
            date_of_birth=date(1992, 3, 20),
            gender="female",
            phone="+15552223333",
        )
        detail_url = reverse("patient-detail", kwargs={"pk": patient.id})
        self.client.force_authenticate(user=self.user_a)

        get_resp = self.client.get(detail_url)
        self.assertEqual(get_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(get_resp.data["name"], "Jane Roe")

        put_resp = self.client.put(
            detail_url,
            {
                "name": "Jane Roe Updated",
                "date_of_birth": "1992-03-20",
                "gender": "female",
                "phone": "+15552224444",
                "address": "456 Wellness Blvd",
            },
            format="json",
        )
        self.assertEqual(put_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(put_resp.data["name"], "Jane Roe Updated")

        del_resp = self.client.delete(detail_url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Patient.objects.filter(pk=patient.id).exists())

    def test_other_user_cannot_access_patient_returns_403(self):
        patient = Patient.objects.create(
            created_by=self.user_a,
            name="Private Patient",
            date_of_birth=date(1995, 7, 10),
            gender="other",
            phone="+15553334444",
        )
        detail_url = reverse("patient-detail", kwargs={"pk": patient.id})
        self.client.force_authenticate(user=self.user_b)

        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.delete(detail_url).status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_future_dob_and_phone_rejected(self):
        self.client.force_authenticate(user=self.user_a)
        bad_payload = {
            **self.valid_payload,
            "date_of_birth": (date.today() + timedelta(days=5)).isoformat(),
            "phone": "abc",
        }
        response = self.client.post(self.list_create_url, bad_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("date_of_birth", response.data["details"])
        self.assertIn("phone", response.data["details"])
