from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('ads', '0003_alter_ad_cta_text_alter_ad_external_ad_id'),
    ]

    operations = [
        migrations.AddField(
            model_name='ad',
            name='is_relevant',
            field=models.BooleanField(blank=True, default=None, help_text='Whether this ad is actually from the tracked competitor (null=unchecked)', null=True),
        ),
    ]
