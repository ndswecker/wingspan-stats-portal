from django.core.validators import RegexValidator
from django.db import models

from .external_references import BirdExternalReferences


class HummingbirdGroup(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class HummingbirdBenefit(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class HummingbirdCard(BirdExternalReferences):
    code = models.SlugField(
        max_length=150,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[a-z0-9]+(-[a-z0-9]+)*\Z",
                message="Use lowercase ASCII letters and digits separated by single hyphens.",
            ),
        ],
        help_text="Permanent identifier for imports and hummingbird card URLs, e.g. amethyst-woodstar.",
    )
    common_name = models.CharField(max_length=150)
    scientific_name = models.CharField(max_length=150)
    hummingbird_group = models.ForeignKey(
        HummingbirdGroup,
        on_delete=models.PROTECT,
        related_name="hummingbird_cards",
    )
    hummingbird_benefit = models.ForeignKey(
        HummingbirdBenefit,
        on_delete=models.PROTECT,
        related_name="hummingbird_cards",
    )
    beak_left = models.BooleanField(default=False)
    beak_right = models.BooleanField(default=False)

    def __str__(self):
        return self.common_name
