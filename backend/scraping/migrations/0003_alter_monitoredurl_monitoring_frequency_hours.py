"""
Change default monitoring frequency from 24h → 360h (15 days).

Existing monitored URLs are NOT updated — only new URLs created after
this migration will default to 360 hours. If you want to bulk-update
existing rows, run:

    UPDATE scraping_monitoredurl SET monitoring_frequency_hours = 360;
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("scraping", "0002_alter_monitoredurl_options_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="monitoredurl",
            name="monitoring_frequency_hours",
            field=models.PositiveIntegerField(
                default=360,
                help_text="How often to scrape this URL, in hours. Fixed system-wide at 360h (15 days).",
            ),
        ),
    ]
