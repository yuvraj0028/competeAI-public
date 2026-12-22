from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from auth_service.models import User, Organization
from competitors.models import Competitor

class CompetitorTests(APITestCase):
    def setUp(self):
        # Create Org A
        self.org_a = Organization.objects.create(name="Org A")
        self.user_a = User.objects.create_user(
            email="user_a@test.com",
            password="Password123!",
            organization=self.org_a
        )
        
        # Create Org B
        self.org_b = Organization.objects.create(name="Org B")
        self.user_b = User.objects.create_user(
            email="user_b@test.com",
            password="Password123!",
            organization=self.org_b
        )
        
        self.list_url = reverse('competitors:competitor-list')
        
    def get_headers(self, user):
        from auth_service.services.token_service import TokenService
        tokens = TokenService().generate_tokens(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {tokens['access']}"}

    def test_create_competitor(self):
        """Verify that a user can create a competitor for their org."""
        headers = self.get_headers(self.user_a)
        payload = {
            "name": "Competitor X",
            "domain": "competitorx.com"
        }
        response = self.client.post(self.list_url, data=payload, **headers)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Competitor.objects.count(), 1)
        
        comp = Competitor.objects.first()
        self.assertEqual(comp.organization, self.org_a)
        self.assertEqual(comp.name, "Competitor X")

    def test_multi_tenant_isolation(self):
        """Verify that users only see competitors from their own org."""
        # Create a competitor for Org B
        Competitor.objects.create(
            organization=self.org_b,
            name="Org B Competitor",
            domain="org-b.com"
        )
        
        # Authenticate as User A
        headers_a = self.get_headers(self.user_a)
        response = self.client.get(self.list_url, **headers_a)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should NOT see Org B's competitor
        self.assertEqual(len(response.data["data"]), 0)
        
        # Authenticate as User B
        headers_b = self.get_headers(self.user_b)
        response = self.client.get(self.list_url, **headers_b)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # SHOULD see Org B's competitor
        self.assertEqual(len(response.data["data"]), 1)

    def test_duplicate_domain_prevention(self):
        """Verify that duplicate domains within the same org are blocked."""
        headers = self.get_headers(self.user_a)
        payload = {
            "name": "Comp 1",
            "domain": "duplicate.com"
        }
        self.client.post(self.list_url, data=payload, **headers)
        
        # Try to create another with same domain for same org
        response = self.client.post(self.list_url, data=payload, **headers)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already exists", response.data["error"])

    def test_unauthenticated_access(self):
        """Verify that unauthenticated users cannot access the API."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
