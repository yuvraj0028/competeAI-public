"""
DRF serializers for the scraping app.
"""

from rest_framework import serializers

from scraping.models import MonitoredURL, ScrapeJob


class MonitoredURLSerializer(serializers.ModelSerializer):
    """Serializer for MonitoredURL — used for both creation and listing."""

    class Meta:
        model = MonitoredURL
        fields = [
            "id",
            "url",
            "label",
            "page_type",
            "monitoring_frequency_hours",
            "requires_javascript",
            "scrape_status",
            "consecutive_failures",
            "is_active",
            "last_scraped_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "monitoring_frequency_hours",  # Fixed at system level — not user-configurable
            "scrape_status",
            "consecutive_failures",
            "is_active",
            "last_scraped_at",
            "created_at",
            "updated_at",
        ]


class ScrapeJobSerializer(serializers.ModelSerializer):
    """Read-only serializer for ScrapeJob audit trail."""

    class Meta:
        model = ScrapeJob
        fields = [
            "id",
            "monitored_url",
            "status",
            "error_message",
            "retry_count",
            "started_at",
            "completed_at",
            "created_at",
        ]
        read_only_fields = fields
