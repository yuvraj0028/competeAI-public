from django.db import migrations


class Migration(migrations.Migration):
    """
    Historical partitioning attempt (pg_partman) was reverted in 0005.
    Kept as a no-op so migration history/graph stays intact without requiring
    the pg_partman extension on self-hosted Postgres.
    """

    dependencies = [
        ('snapshots', '0002_scrapecheck_pagesnapshot_detected_language_and_more'),
    ]

    operations = [
        migrations.RunSQL(sql="", reverse_sql=""),
    ]
