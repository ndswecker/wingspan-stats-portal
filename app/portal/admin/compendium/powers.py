from django.contrib import admin

from ...models import BirdCardPowerCategory, PowerCategory, PowerColor
from .references import BirdReferenceAdmin


@admin.register(PowerColor)
class PowerColorAdmin(BirdReferenceAdmin):
    list_display = ("id", "name", "activation_timing", "description", "bird_count")
    search_fields = ("name", "activation_timing", "description")


admin.site.register(PowerCategory, BirdReferenceAdmin)


@admin.register(BirdCardPowerCategory)
class BirdCardPowerCategoryAdmin(admin.ModelAdmin):
    list_display = ("bird_card", "power_category")
    list_filter = ("power_category", "bird_card__card_set")
    search_fields = (
        "bird_card__common_name",
        "bird_card__scientific_name",
        "power_category__name",
    )
    list_select_related = ("bird_card", "power_category")
    autocomplete_fields = ("bird_card",)
    ordering = ("bird_card__common_name", "power_category__name")
