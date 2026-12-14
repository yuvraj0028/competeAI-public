from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('snapshots', '0003_partition_page_snapshots'),
    ]

    operations = [
        migrations.RunSQL(
            sql="DROP TABLE IF EXISTS page_snapshots_old CASCADE;",
            reverse_sql=""
        ),
    ]
