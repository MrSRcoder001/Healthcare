"""Tests for user registration, JWT login, token refresh, and profile retrieval."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AuthenticationAPITests(APITestCase):
    """Test suite for /api/auth/ endpoints."""

    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")
        self.refresh_url = reverse("auth-token-refresh")
        self.me_url = reverse("auth-me")

    def test_register_user_success(self):
        payload = {
            "name": "Alice Johnson",
            "email": "Alice@Example.com",
            "password": "StrongPassword!123",
        }
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user"]["email"], "alice@example.com")
        self.assertIn("access", response.data["tokens"])
        self.assertIn("refresh", response.data["tokens"])
        self.assertTrue(User.objects.filter(email="alice@example.com").exists())

    def test_register_duplicate_email_fails(self):
        User.objects.create_user(
            email="alice@example.com",
            name="Alice",
            password="StrongPassword!123",
        )
        response = self.client.post(
            self.register_url,
            {
                "name": "Alice Two",
                "email": "ALICE@example.com",
                "password": "StrongPassword!123",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("details", response.data)

    def test_register_weak_password_fails(self):
        response = self.client.post(
            self.register_url,
            {
                "name": "Bob Smith",
                "email": "bob@example.com",
                "password": "123",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success_and_me_endpoint(self):
        User.objects.create_user(
            email="alice@example.com",
            name="Alice Johnson",
            password="StrongPassword!123",
        )
        login_response = self.client.post(
            self.login_url,
            {"email": "alice@example.com", "password": "StrongPassword!123"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_response.data)
        self.assertIn("refresh", login_response.data)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}")
        me_response = self.client.get(self.me_url)
        self.assertEqual(me_response.status_code, status.HTTP_200_OK)
        self.assertEqual(me_response.data["email"], "alice@example.com")

        refresh_response = self.client.post(
            self.refresh_url,
            {"refresh": login_response.data["refresh"]},
            format="json",
        )
        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_response.data)

    def test_login_invalid_credentials_returns_401(self):
        User.objects.create_user(
            email="alice@example.com",
            name="Alice Johnson",
            password="StrongPassword!123",
        )
        response = self.client.post(
            self.login_url,
            {"email": "alice@example.com", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
