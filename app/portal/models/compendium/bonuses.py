from django.core.validators import RegexValidator
from django.db import models

from .card_sets import CardSet


class BonusCard(models.Model):
    card_set = models.ForeignKey(
        CardSet,
        on_delete=models.PROTECT,
        related_name="bonus_cards",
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
        help_text="Permanent identifier for imports and bonus card URLs, e.g. bird-feeder.",
    )
    name = models.CharField(max_length=100)
    is_automa = models.BooleanField(
        default=False,
        help_text="Select only for bonus cards specific to Automa play.",
    )
    condition = models.TextField()
    scoring_text = models.TextField(null=True, blank=True)
    explanatory_text = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class RoundGoal(models.Model):
    card_set = models.ForeignKey(
        CardSet,
        on_delete=models.PROTECT,
        related_name="round_goals",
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
        help_text="Permanent identifier for imports and round goal URLs, e.g. forest-birds.",
    )
    title = models.CharField(max_length=255)
    description = models.TextField()

    def __str__(self):
        return self.title
