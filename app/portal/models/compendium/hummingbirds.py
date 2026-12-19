from django.db import models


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


class HummingbirdCard(models.Model):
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
