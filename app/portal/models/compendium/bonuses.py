from django.db import models

from .card_sets import CardSet


class BonusCard(models.Model):
    card_set = models.ForeignKey(
        CardSet,
        on_delete=models.PROTECT,
        related_name="bonus_cards",
    )
    name = models.CharField(max_length=100)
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
    title = models.CharField(max_length=255)
    description = models.TextField()

    def __str__(self):
        return self.title
