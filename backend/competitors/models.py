from django.db import models
from auth_service.models import Organization
from auth_service.managers import TenantManager

class Competitor(models.Model):
    """
    Core competitor entity. Every competitor belongs to an Organization.
    """
    class DiscoveryStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        DISCO = "discover_pages", "Discover Pages"
        PARTIAL = "partial", "Partial"
        ACTIVE = "active", "Active"

    organization = models.ForeignKey(
        Organization, 
        on_delete=models.CASCADE, 
        related_name="competitors"
    )
    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255)
    discovery_status = models.CharField(
        max_length=20,
        choices=DiscoveryStatus.choices,
        default=DiscoveryStatus.PENDING,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = TenantManager()

    class Meta:
        db_table = "competitors"
        ordering = ["name"]
        unique_together = ["organization", "domain"]

    def __str__(self) -> str:
        return self.name
