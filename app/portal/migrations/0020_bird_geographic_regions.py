import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("portal", "0019_bird_external_references"),
    ]

    operations = [
        migrations.CreateModel(
            name="GeographicRegion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.SlugField(max_length=50, unique=True)),
                ("name", models.CharField(max_length=100, unique=True)),
                ("description", models.TextField(blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name="BirdCardGeographicRegion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("bird_card", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="geographic_region_links",
                    to="portal.birdcard",
                )),
                ("geographic_region", models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name="bird_card_links",
                    to="portal.geographicregion",
                )),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(
                        fields=("bird_card", "geographic_region"),
                        name="unique_bird_card_geographic_region",
                    ),
                ],
            },
        ),
        migrations.AddField(
            model_name="birdcard",
            name="geographic_regions",
            field=models.ManyToManyField(
                related_name="bird_cards",
                through="portal.BirdCardGeographicRegion",
                to="portal.geographicregion",
            ),
        ),
    ]
