from django.contrib import admin

from ...models import BonusCard, RoundGoal


@admin.register(BonusCard)
class BonusCardAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "card_set", "is_automa", "condition", "scoring_text")
    list_filter = ("card_set", "is_automa")
    search_fields = ("code", "name", "condition", "scoring_text", "explanatory_text")
    list_select_related = ("card_set",)
    ordering = ("name",)
    fields = (
        "code", "name", "card_set", "is_automa",
        "condition", "scoring_text", "explanatory_text",
    )

    def get_readonly_fields(self, request, obj=None):
        fields = super().get_readonly_fields(request, obj)
        if obj is not None:
            return (*fields, "code")
        return fields


@admin.register(RoundGoal)
class RoundGoalAdmin(admin.ModelAdmin):
    list_display = ("title", "code", "card_set", "description")
    list_filter = ("card_set",)
    search_fields = ("code", "title", "description")
    list_select_related = ("card_set",)
    ordering = ("title",)
    fields = ("code", "title", "card_set", "description")

    def get_readonly_fields(self, request, obj=None):
        fields = super().get_readonly_fields(request, obj)
        if obj is not None:
            return (*fields, "code")
        return fields
