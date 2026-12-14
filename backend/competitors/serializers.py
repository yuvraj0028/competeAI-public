"""
DRF serializers for the competitors app.
"""

from rest_framework import serializers

from competitors.models import Competitor


class CompetitorSerializer(serializers.ModelSerializer):
    """
    Serializer for the Competitor model.
    """
    class Meta:
        model = Competitor
        fields = ["id", "name", "domain", "discovery_status", "is_active", "created_at", "updated_at"]
        read_only_fields = ["id", "discovery_status", "created_at", "updated_at"]


class DomainDiscoverySerializer(serializers.Serializer):
    """
    Input serializer for the URL discovery endpoint.

    Validates the domain format to prevent SSRF and injection attacks.
    """
    domain = serializers.CharField(
        max_length=255,
        help_text="Root domain to discover URLs for (e.g. 'linear.app').",
    )

    def validate_domain(self, value: str) -> str:
        """Sanitize and validate the domain input."""
        import re
        import ipaddress

        # Strip protocol/path if user accidentally includes them
        value = value.strip()
        value = value.replace("https://", "").replace("http://", "")
        value = value.split("/")[0]  # Remove any path
        value = value.split("?")[0]  # Remove any query string
        value = value.split("#")[0]  # Remove any fragment
        value = value.lower().strip()

        if not value:
            raise serializers.ValidationError("Domain cannot be empty.")

        # Block IP addresses (prevent SSRF)
        try:
            ipaddress.ip_address(value)
            raise serializers.ValidationError("IP addresses are not allowed. Please provide a domain name.")
        except ValueError:
            pass  # Not an IP — good

        # Validate domain format
        domain_regex = re.compile(
            r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$"
        )
        if not domain_regex.match(value):
            raise serializers.ValidationError(
                f"'{value}' is not a valid domain. Expected format: example.com"
            )

        # Block localhost and internal domains
        blocked_domains = {"localhost", "127.0.0.1", "0.0.0.0", "internal", "local"}
        if any(value.endswith(b) or value == b for b in blocked_domains):
            raise serializers.ValidationError("Internal domains are not allowed.")

        return value


class DiscoveredURLSerializer(serializers.Serializer):
    """
    Output serializer for a single discovered URL.
    Read-only — used for rendering discovery results.
    """
    url = serializers.URLField()
    label = serializers.CharField()
    page_type = serializers.CharField()
    source = serializers.CharField()
    confidence = serializers.FloatField()


class BulkAddURLSerializer(serializers.Serializer):
    """
    Input serializer for bulk-adding discovered URLs to monitoring.

    Each item in the ``urls`` list represents a URL the user selected
    from the discovery wizard.
    """

    class URLItemSerializer(serializers.Serializer):
        url = serializers.URLField()
        label = serializers.CharField(max_length=100)
        page_type = serializers.CharField(max_length=20, default="other")

    urls = serializers.ListField(
        child=URLItemSerializer(),
        min_length=1,
        max_length=50,
        help_text="List of URLs to add for monitoring.",
    )
