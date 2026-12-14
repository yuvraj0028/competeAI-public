from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from auth_service.models import User, Organization


class AuthSecurityTests(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth_service:register')
        self.login_url = reverse('auth_service:login')
        self.refresh_url = reverse('auth_service:token-refresh')
        self.valid_payload = {
            "organization_name": "Test Org",
            "email": "admin@example.com",
            "password": "Password123!",
            "password_confirm": "Password123!",
            "first_name": "Admin",
            "last_name": "User"
        }

    def test_password_complexity_failure(self):
        """Test that passwords without complexity requirements fail validation."""
        invalid_passwords = [
            "password",        # No uppercase, no digit, no special
            "PASSWORD123!",    # No lowercase
            "Password!",       # No digit
            "Password123",     # No special character
            "Pass1!",          # Too short (MinimumLengthValidator)
        ]

        for pwd in invalid_passwords:
            payload = self.valid_payload.copy()
            payload["password"] = pwd
            payload["password_confirm"] = pwd
            response = self.client.post(self.register_url, payload, format='json')
            self.assertEqual(
                response.status_code,
                status.HTTP_400_BAD_REQUEST,
                f"Password '{pwd}' should have failed validation"
            )
            self.assertIn("password", response.data)

    def test_registration_tokens_in_header(self):
        """Test that access and refresh tokens are in headers upon registration."""
        response = self.client.post(self.register_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Check headers
        self.assertIn("Authorization", response)
        self.assertTrue(response["Authorization"].startswith("Bearer "))
        self.assertIn("X-Refresh-Token", response)

        # Check body
        self.assertNotIn("tokens", response.data)

    def test_login_tokens_in_header(self):
        """Test that access and refresh tokens are in headers upon login."""
        # First register
        self.client.post(self.register_url, self.valid_payload, format='json')

        # Then login
        login_payload = {
            "email": self.valid_payload["email"],
            "password": self.valid_payload["password"]
        }
        response = self.client.post(self.login_url, login_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Check headers
        self.assertIn("Authorization", response)
        self.assertIn("X-Refresh-Token", response)

        # Check body
        self.assertNotIn("tokens", response.data)

    def test_token_refresh_from_header(self):
        """Test that TokenRefreshView reads from header and returns in header."""
        # 1. Register to get a refresh token
        reg_response = self.client.post(self.register_url, self.valid_payload, format='json')
        refresh_token = reg_response["X-Refresh-Token"]

        # 2. Call refresh endpoint with token in header
        response = self.client.post(self.refresh_url, {}, headers={"X-Refresh-Token": refresh_token})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # 3. Check access token in header
        self.assertIn("Authorization", response)
        self.assertTrue(response["Authorization"].startswith("Bearer "))

    def test_organization_details_with_jwt_resolution(self):
        """Test that organization details can be retrieved (verifies middleware JWT resolution)."""
        # 1. Register to create org and user
        reg_response = self.client.post(self.register_url, self.valid_payload, format='json')
        access_token = reg_response["Authorization"]

        # 2. Call organization endpoint with JWT
        # The middleware should now correctly resolve the org even before DRF auth
        response = self.client.get(
            reverse('auth_service:organization'),
            headers={"Authorization": access_token}
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.valid_payload["organization_name"])
