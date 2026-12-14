from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("notifications", "0004_notification"),
    ]

    operations = [
        migrations.RunSQL(
            sql=[
                "DROP TABLE IF EXISTS war_room_annotations CASCADE;",
                "DROP TABLE IF EXISTS war_room_comments CASCADE;",
                "DROP TABLE IF EXISTS war_room_boards CASCADE;",
            ],
            reverse_sql=[
                "CREATE TABLE war_room_boards (id serial PRIMARY KEY);",
                "CREATE TABLE war_room_annotations (id serial PRIMARY KEY);",
                "CREATE TABLE war_room_comments (id serial PRIMARY KEY);",
            ],
        ),
    ]
