from django.db import models


class CardSet(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(null=True, blank=True)
    release_year = models.SmallIntegerField(null=True, blank=True)

    def __str__(self):
        return self.name
