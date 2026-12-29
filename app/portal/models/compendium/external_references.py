from django.core.validators import RegexValidator
from django.db import models


class BirdExternalReferences(models.Model):
    """Optional profile and photo references stored on each concrete card."""

    ebird_species_code = models.CharField(
        max_length=30,
        blank=True,
        default="",
        validators=[RegexValidator(r"^[a-z0-9]+\Z", "Use lowercase ASCII letters and digits.")],
    )
    macaulay_asset_id = models.CharField(
        max_length=30,
        blank=True,
        default="",
        validators=[RegexValidator(r"^[0-9]+\Z", "Use ASCII digits only.")],
    )
    photographer = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        abstract = True
        constraints = [
            models.CheckConstraint(
                name="%(class)s_photo_pair",
                condition=(
                    models.Q(macaulay_asset_id="", photographer="")
                    | (~models.Q(macaulay_asset_id="") & ~models.Q(photographer=""))
                ),
                violation_error_message="Supply both the Macaulay asset ID and photographer or leave both blank.",
            ),
        ]
