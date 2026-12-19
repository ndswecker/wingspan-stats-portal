from django.contrib import admin
from django.db.models import Count

from ...models import CardSet
from .references import BirdReferenceAdmin


@admin.register(CardSet)
class CardSetAdmin(BirdReferenceAdmin):
    list_display = (
        "id", "name", "code", "release_year", "bird_count",
        "bonus_card_count", "round_goal_count",
    )
    search_fields = ("name", "code", "description")

    def get_queryset(self, request):
        # Each join can multiply rows from the other two collections.
        return super().get_queryset(request).annotate(
            total_bonus_cards=Count("bonus_cards", distinct=True),
            total_round_goals=Count("round_goals", distinct=True),
        )

    @admin.display(description="Bonus cards", ordering="total_bonus_cards")
    def bonus_card_count(self, obj):
        return obj.total_bonus_cards

    @admin.display(description="Round goals", ordering="total_round_goals")
    def round_goal_count(self, obj):
        return obj.total_round_goals
