from django.contrib import admin

from ...models import HummingbirdBenefit, HummingbirdCard, HummingbirdGroup
from .references import BirdReferenceAdmin


@admin.register(HummingbirdGroup, HummingbirdBenefit)
class HummingbirdReferenceAdmin(BirdReferenceAdmin):
    bird_relation = "hummingbird_cards"


@admin.register(HummingbirdCard)
class HummingbirdCardAdmin(admin.ModelAdmin):
    list_display = (
        "common_name",
        "scientific_name",
        "hummingbird_group",
        "hummingbird_benefit",
        "beak_left",
        "beak_right",
    )
    list_filter = ("hummingbird_group", "hummingbird_benefit", "beak_left", "beak_right")
    search_fields = ("common_name", "scientific_name")
    list_select_related = ("hummingbird_group", "hummingbird_benefit")
    ordering = ("common_name",)
