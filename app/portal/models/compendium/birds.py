from django.core.validators import RegexValidator
from django.db import models

from .card_sets import CardSet
from .external_references import BirdExternalReferences
from .powers import BirdCardPowerCategory, PowerCategory, PowerColor


class NestType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class Habitat(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class GeographicRegion(models.Model):
    code = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class BirdCard(BirdExternalReferences):
    card_set = models.ForeignKey(
        CardSet,
        on_delete=models.PROTECT,
        related_name="bird_cards",
    )
    code = models.SlugField(
        max_length=150,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[a-z0-9]+(-[a-z0-9]+)*\Z",
                message="Use lowercase ASCII letters and digits separated by single hyphens.",
            ),
        ],
        help_text="Permanent identifier for imports and profile URLs, e.g. american-robin.",
    )
    common_name = models.CharField(max_length=150)
    scientific_name = models.CharField(max_length=150)

    power_color = models.ForeignKey(
        PowerColor,
        on_delete=models.PROTECT,
        related_name="bird_cards",
    )
    power_text = models.TextField(blank=True)
    is_predator = models.BooleanField(default=False)
    is_flocking = models.BooleanField(default=False)
    has_bonus_card_power = models.BooleanField(default=False)

    nest_type = models.ForeignKey(
        NestType,
        on_delete=models.PROTECT,
        related_name="bird_cards",
        null=True,
        blank=True,
    )
    egg_capacity = models.SmallIntegerField()
    victory_points = models.SmallIntegerField()
    # NULL represents the printed wildcard (*).
    wingspan_cm = models.SmallIntegerField(null=True, blank=True)
    beak_left = models.BooleanField(default=False)
    beak_right = models.BooleanField(default=False)
    flavor_text = models.TextField()
    food_cost = models.SmallIntegerField()

    habitats = models.ManyToManyField(
        Habitat,
        through="BirdCardHabitat",
        related_name="bird_cards",
    )
    geographic_regions = models.ManyToManyField(
        GeographicRegion,
        through="BirdCardGeographicRegion",
        related_name="bird_cards",
    )
    power_categories = models.ManyToManyField(
        PowerCategory,
        through=BirdCardPowerCategory,
        related_name="bird_cards",
        blank=True,
    )

    def __str__(self):
        return self.common_name


class BirdCardHabitat(models.Model):
    bird_card = models.ForeignKey(
        BirdCard,
        on_delete=models.CASCADE,
        related_name="habitat_links",
    )
    habitat = models.ForeignKey(
        Habitat,
        on_delete=models.PROTECT,
        related_name="bird_card_links",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["bird_card", "habitat"],
                name="unique_bird_card_habitat",
            ),
        ]

    def __str__(self):
        return f"{self.bird_card} - {self.habitat}"


class BirdCardGeographicRegion(models.Model):
    bird_card = models.ForeignKey(
        BirdCard,
        on_delete=models.CASCADE,
        related_name="geographic_region_links",
    )
    geographic_region = models.ForeignKey(
        GeographicRegion,
        on_delete=models.PROTECT,
        related_name="bird_card_links",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["bird_card", "geographic_region"],
                name="unique_bird_card_geographic_region",
            ),
        ]

    def __str__(self):
        return f"{self.bird_card} - {self.geographic_region}"


class PayableCost(models.Model):
    """One complete payment option, including any card-specific substitutions."""

    bird_card = models.ForeignKey(
        BirdCard,
        on_delete=models.CASCADE,
        related_name="payable_costs",
    )
    invertebrate = models.SmallIntegerField(default=0)
    seed = models.SmallIntegerField(default=0)
    fish = models.SmallIntegerField(default=0)
    fruit = models.SmallIntegerField(default=0)
    rodent = models.SmallIntegerField(default=0)
    nectar = models.SmallIntegerField(default=0)
    wild = models.SmallIntegerField(default=0)
    card_in_hand = models.SmallIntegerField(default=0)
    card_on_board = models.SmallIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "bird_card",
                    "invertebrate",
                    "seed",
                    "fish",
                    "fruit",
                    "rodent",
                    "nectar",
                    "wild",
                    "card_in_hand",
                    "card_on_board",
                ],
                name="unique_bird_card_payment_option",
            ),
        ]

    def __str__(self):
        return f"{self.bird_card} - payment option {self.pk}"
