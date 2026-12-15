"""Create the one global appearance record with the default colour."""

from django.db import migrations

DEFAULT_PRIMARY_COLOR = "#2563EB"


def create_default_appearance(apps, schema_editor):
    """Insert row 1, unless it is already there."""
    SiteAppearance = apps.get_model("core", "SiteAppearance")
    SiteAppearance.objects.get_or_create(
        id=1,
        defaults={"primary_color": DEFAULT_PRIMARY_COLOR},
    )


def remove_default_appearance(apps, schema_editor):
    """Remove row 1 again. No other record was ever allowed."""
    SiteAppearance = apps.get_model("core", "SiteAppearance")
    SiteAppearance.objects.filter(id=1).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0002_siteappearance"),
    ]

    operations = [
        migrations.RunPython(create_default_appearance, remove_default_appearance),
    ]
