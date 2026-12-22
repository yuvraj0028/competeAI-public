from io import StringIO

from django.core.management import call_command
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_service.models import Organization, User
from auth_service.serializers import RegisterSerializer
from auth_service.services.token_service import TokenService


class AuthSecurityTests(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth_service:register')
        self.login_url = reverse('auth_service:login')
        self.refresh_url = reverse('auth_service:token-refresh')
        self.organization_url = reverse('auth_service:organization')
        self.email = 'admin@example.com'
        self.password = 'Password123!'
        self.organization_name = 'Test Org'

        call_command(
            'bootstrap_admin',
            email=self.email,
            password=self.password,
            org=self.organization_name,
            stdout=StringIO(),
        )
        self.user = User.objects.get(email=self.email)
        self.organization = Organization.objects.get(name=self.organization_name)

    def test_open_registration_is_closed(self):
        """Open signup is disabled on self-hosted installs; use bootstrap_admin."""
        payload = {
            'organization_name': 'Another Org',
            'email': 'new@example.com',
            'password': self.password,
            'password_confirm': self.password,
        }
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(response.data['success'])

    def test_password_complexity_failure(self):
        """Passwords without complexity requirements fail serializer validation."""
        invalid_passwords = [
            'password',        # No uppercase, no digit, no special
            'PASSWORD123!',    # No lowercase
            'Password!',       # No digit
            'Password123',     # No special character
            'Pass1!',          # Too short (MinimumLengthValidator)
        ]
        for pwd in invalid_passwords:
            serializer = RegisterSerializer(data={
                'organization_name': self.organization_name,
                'email': 'new@example.com',
                'password': pwd,
                'password_confirm': pwd,
            })
            self.assertFalse(
                serializer.is_valid(),
                f"Password '{pwd}' should have failed validation",
            )
            self.assertIn('password', serializer.errors)

    def test_login_tokens_in_cookies(self):
        """Login sets HttpOnly JWT cookies and does not leak tokens in headers or body."""
        response = self.client.post(
            self.login_url,
            {'email': self.email, 'password': self.password},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access_token', response.cookies)
        self.assertIn('refresh_token', response.cookies)
        self.assertTrue(response.cookies['access_token']['httponly'])
        self.assertTrue(response.cookies['refresh_token']['httponly'])
        self.assertNotIn('Authorization', response)
        self.assertNotIn('X-Refresh-Token', response)
        self.assertNotIn('tokens', response.data['data'])

    def test_login_rejects_invalid_credentials(self):
        response = self.client.post(
            self.login_url,
            {'email': self.email, 'password': 'WrongPassword1!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn('access_token', response.cookies)

    def test_token_refresh_from_cookie(self):
        """TokenRefreshView rotates the access token from the refresh cookie."""
        tokens = TokenService().generate_tokens(self.user)
        self.client.cookies['refresh_token'] = tokens['refresh']

        response = self.client.post(self.refresh_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access_token', response.cookies)
        self.assertIn('refresh_token', response.cookies)
        self.assertNotEqual(response.cookies['access_token'].value, tokens['access'])

    def test_token_refresh_requires_cookie(self):
        response = self.client.post(self.refresh_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_organization_details_with_jwt_resolution(self):
        """TenantMiddleware resolves the org from the JWT (header or cookie)."""
        tokens = TokenService().generate_tokens(self.user)

        by_header = self.client.get(
            self.organization_url,
            headers={'Authorization': f"Bearer {tokens['access']}"},
        )
        self.assertEqual(by_header.status_code, status.HTTP_200_OK)
        self.assertEqual(by_header.data['data']['name'], self.organization_name)

        self.client.cookies['access_token'] = tokens['access']
        by_cookie = self.client.get(self.organization_url)
        self.assertEqual(by_cookie.status_code, status.HTTP_200_OK)
        self.assertEqual(by_cookie.data['data']['name'], self.organization_name)
