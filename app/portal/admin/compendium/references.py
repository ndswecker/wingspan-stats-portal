from django.contrib import admin
from django.db.models import Count


EXTERNAL_REFERENCES_FIELDSET = ("eBird and Macaulay Library", {
    "fields": ("ebird_species_code", "macaulay_asset_id", "photographer"),
    "description": (
        "Enter the asset ID and photographer together or leave both blank. "
        "The next Compendium import will overwrite changes made only in admin."
    ),
})


class BirdReferenceAdmin(admin.ModelAdmin):
    """Common list and sortable count for reference data shared by bird cards."""

    list_display = ("id", "name", "description", "bird_count")
    search_fields = ("name", "description")
    ordering = ("name",)
    bird_relation = "bird_cards"

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            total_birds=Count(self.bird_relation, distinct=True),
        )

    @admin.display(description="Birds", ordering="total_birds")
    def bird_count(self, obj):
        return obj.total_birds
