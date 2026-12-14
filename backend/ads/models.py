from django.db import models


class AdVariantGroup(models.Model):
    """
    Groups multiple ad variants that share the same underlying theme/campaign
    (identified via AI clustering).
    """
    organization = models.ForeignKey(
        'auth_service.Organization', on_delete=models.CASCADE, related_name='ad_variant_groups'
    )
    competitor = models.ForeignKey(
        'competitors.Competitor', on_delete=models.CASCADE, related_name='ad_variant_groups'
    )
    theme = models.CharField(
        max_length=255, help_text="AI-assigned campaign theme or messaging category")
    winning_ad = models.ForeignKey(
        'Ad', null=True, blank=True, on_delete=models.SET_NULL, related_name='winning_for',
        help_text="The highest performing ad in this variant group"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Theme: {self.theme} ({self.competitor.name})"


class Ad(models.Model):
    """
    Represents a single creative instance of a competitor ad on a platform (Meta, Google).
    """
    PLATFORM_CHOICES = [
        ('meta', 'Meta (Facebook/Instagram)'),
        ('google', 'Google Ads'),
    ]

    organization = models.ForeignKey(
        'auth_service.Organization', on_delete=models.CASCADE, related_name='competitor_ads'
    )
    competitor = models.ForeignKey(
        'competitors.Competitor', on_delete=models.CASCADE, related_name='ads'
    )

    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    external_ad_id = models.CharField(
        max_length=512, db_index=True, help_text="Platform-specific ad ID")

    # Ad Creative Info
    headline = models.TextField(blank=True)
    body_text = models.TextField(blank=True)
    cta_text = models.TextField(null=True, blank=True)
    # Adding URL just in case
    media_url = models.URLField(max_length=1024, null=True, blank=True)
    media_s3_key = models.CharField(max_length=512, null=True, blank=True)
    media_hash = models.CharField(
        max_length=64, null=True, blank=True, help_text="Perceptual hash for dedup")
    landing_url = models.URLField(max_length=2000, null=True, blank=True)

    # Grouping
    variant_group = models.ForeignKey(
        AdVariantGroup, null=True, blank=True, on_delete=models.SET_NULL, related_name='ads'
    )

    # Scoring & Performance metrics
    estimated_spend = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True)
    longevity_days = models.IntegerField(
        default=0, help_text="Days the ad has been actively running")
    performance_score = models.FloatField(
        default=0.0, help_text="Calculated 0-100 score")

    # Relevance
    is_relevant = models.BooleanField(
        null=True, blank=True, default=None,
        help_text="Whether this ad is actually from the tracked competitor (null=unchecked)")

    # Lifecycle
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    # AI Analysis (Semantic Theme, Audience, etc)
    ai_analysis = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ['organization', 'platform', 'external_ad_id']
        ordering = ['-first_seen']
        indexes = [
            models.Index(fields=['competitor', '-performance_score']),
            models.Index(fields=['competitor', 'platform', '-first_seen']),
        ]

    def __str__(self):
        return f"[{self.get_platform_display()}] {self.competitor.name} - {self.external_ad_id}"
