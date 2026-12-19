from django.db import models


class PowerColor(models.Model):
    name = models.CharField(max_length=100, unique=True)
    activation_timing = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class PowerCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "power categories"

    def __str__(self):
        return self.name


class BirdCardPowerCategory(models.Model):
    bird_card = models.ForeignKey(
        "BirdCard",
        on_delete=models.CASCADE,
        related_name="power_category_links",
    )
    power_category = models.ForeignKey(
        PowerCategory,
        on_delete=models.PROTECT,
        related_name="bird_card_links",
    )

    class Meta:
        verbose_name_plural = "bird card power categories"
        constraints = [
            models.UniqueConstraint(
                fields=["bird_card", "power_category"],
                name="unique_bird_card_power_category",
            ),
        ]

    def __str__(self):
        return f"{self.bird_card} - {self.power_category}"
