import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("portal", "0018_roundgoal_code"),
    ]

    operations = []
    for card in ("birdcard", "hummingbirdcard"):
        operations.extend([
            migrations.AddField(
                model_name=card,
                name="ebird_species_code",
                field=models.CharField(
                    blank=True,
                    default="",
                    max_length=30,
                    validators=[django.core.validators.RegexValidator(
                        r"^[a-z0-9]+\Z", "Use lowercase ASCII letters and digits."
                    )],
                ),
            ),
            migrations.AddField(
                model_name=card,
                name="macaulay_asset_id",
                field=models.CharField(
                    blank=True,
                    default="",
                    max_length=30,
                    validators=[django.core.validators.RegexValidator(
                        r"^[0-9]+\Z", "Use ASCII digits only."
                    )],
                ),
            ),
            migrations.AddField(
                model_name=card,
                name="photographer",
                field=models.CharField(blank=True, default="", max_length=255),
            ),
            migrations.AddConstraint(
                model_name=card,
                constraint=models.CheckConstraint(
                    name=f"{card}_photo_pair",
                    condition=(
                        models.Q(macaulay_asset_id="", photographer="")
                        | (~models.Q(macaulay_asset_id="") & ~models.Q(photographer=""))
                    ),
                    violation_error_message="Supply both the Macaulay asset ID and photographer or leave both blank.",
                ),
            ),
        ])
