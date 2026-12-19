from django.contrib import admin

from ...models import BonusCard, RoundGoal


@admin.register(BonusCard)
class BonusCardAdmin(admin.ModelAdmin):
    list_display = ("name", "card_set", "condition", "scoring_text")
    list_filter = ("card_set",)
    search_fields = ("name", "condition", "scoring_text", "explanatory_text")
    list_select_related = ("card_set",)
    ordering = ("name",)


@admin.register(RoundGoal)
class RoundGoalAdmin(admin.ModelAdmin):
    list_display = ("title", "card_set", "description")
    list_filter = ("card_set",)
    search_fields = ("title", "description")
    list_select_related = ("card_set",)
    ordering = ("title",)
