from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models


handle_validator = RegexValidator(
    regex=r"^[a-z][a-z0-9_]{2,31}$",
    message=(
        "Handle must be 3–32 characters, start with a lowercase letter, "
        "and contain only lowercase letters, numbers, and underscores."
    ),
)


class Player(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="player",
        null=True,
        blank=True,
    )

    name = models.CharField(
        max_length=50,
        unique=True,
    )

    handle = models.CharField(
        max_length=32,
        unique=True,
        validators=[handle_validator]
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_public = models.BooleanField(
        default=False,
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class NPC(models.Model):
    name = models.CharField(
        max_length=50,
        unique=True,
    )

    difficulty = models.CharField(
        max_length=32,
        default="unspecified",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
