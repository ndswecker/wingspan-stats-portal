from django.contrib import admin

from ...models import (
    BirdCard,
    BirdCardHabitat,
    BirdCardPowerCategory,
    GeographicRegion,
    Habitat,
    NestType,
    PayableCost,
)
from .references import EXTERNAL_REFERENCES_FIELDSET, BirdReferenceAdmin


admin.site.register((Habitat, NestType), BirdReferenceAdmin)


@admin.register(GeographicRegion)
class GeographicRegionAdmin(BirdReferenceAdmin):
    list_display = ("id", "name", "code", "description", "bird_count")
    search_fields = ("code", "name", "description")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class BirdCardHabitatInline(admin.TabularInline):
    model = BirdCardHabitat
    extra = 0


class BirdCardPowerCategoryInline(admin.TabularInline):
    model = BirdCardPowerCategory
    extra = 0


PAYMENT_FIELDS = (
    "invertebrate",
    "seed",
    "fish",
    "fruit",
    "rodent",
    "nectar",
    "wild",
    "card_in_hand",
    "card_on_board",
)


class PayableCostInline(admin.TabularInline):
    model = PayableCost
    fields = PAYMENT_FIELDS
    extra = 0


@admin.register(BirdCard)
class BirdCardAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "common_name",
        "card_set",
        "power_color",
        "nest_type",
        "egg_capacity",
        "victory_points",
        "food_cost",
        "wingspan",
    )
    list_display_links = ("id", "common_name")
    search_fields = ("code", "common_name", "scientific_name", "power_text", "flavor_text")
    list_filter = (
        "card_set",
        "power_color",
        "nest_type",
        "habitats",
        "geographic_regions",
        "power_categories",
        "is_predator",
        "is_flocking",
        "has_bonus_card_power",
        "food_cost",
        "victory_points",
        "egg_capacity",
    )
    list_select_related = ("card_set", "power_color", "nest_type")
    ordering = ("common_name",)
    readonly_fields = ("region_names",)
    fieldsets = (
        ("Card information", {
            "fields": (
                "code", "common_name", "scientific_name", "card_set", "region_names", "flavor_text",
            ),
        }),
        EXTERNAL_REFERENCES_FIELDSET,
        ("Power", {
            "fields": (
                "power_color", "power_text", "is_predator", "is_flocking",
                "has_bonus_card_power",
            ),
        }),
        ("Card attributes", {
            "fields": (
                "victory_points", "food_cost", "nest_type", "egg_capacity", "wingspan_cm",
            ),
            "description": "Leave wingspan blank only for a printed wildcard (*).",
        }),
        ("Beak direction", {"fields": ("beak_left", "beak_right")}),
    )
    inlines = (BirdCardHabitatInline, BirdCardPowerCategoryInline, PayableCostInline)

    def get_readonly_fields(self, request, obj=None):
        fields = super().get_readonly_fields(request, obj)
        if obj is not None:
            return (*fields, "code")
        return fields

    @admin.display(description="Geographic regions")
    def region_names(self, obj):
        if not obj.pk:
            return None
        return ", ".join(obj.geographic_regions.order_by("name").values_list("name", flat=True)) or None

    @admin.display(description="Wingspan (cm)", ordering="wingspan_cm", empty_value="*")
    def wingspan(self, obj):
        return obj.wingspan_cm


@admin.register(BirdCardHabitat)
class BirdCardHabitatAdmin(admin.ModelAdmin):
    list_display = ("bird_card", "habitat")
    list_filter = ("habitat", "bird_card__card_set")
    search_fields = ("bird_card__common_name", "bird_card__scientific_name", "habitat__name")
    list_select_related = ("bird_card", "habitat")
    autocomplete_fields = ("bird_card",)
    ordering = ("bird_card__common_name", "habitat__name")


class PaymentResourceFilter(admin.SimpleListFilter):
    title = "payment resources"
    parameter_name = "payment_resource"

    def lookups(self, request, model_admin):
        return (
            ("hand", "Uses cards in hand"),
            ("board", "Uses a bird on the board"),
            ("neither", "Uses neither"),
        )

    def queryset(self, request, queryset):
        if self.value() == "hand":
            return queryset.filter(card_in_hand__gt=0)
        if self.value() == "board":
            return queryset.filter(card_on_board__gt=0)
        if self.value() == "neither":
            return queryset.filter(card_in_hand=0, card_on_board=0)
        return queryset


@admin.register(PayableCost)
class PayableCostAdmin(admin.ModelAdmin):
    list_display = ("bird_card", *PAYMENT_FIELDS)
    list_filter = ("bird_card__card_set", PaymentResourceFilter)
    search_fields = ("bird_card__common_name", "bird_card__scientific_name")
    list_select_related = ("bird_card",)
    autocomplete_fields = ("bird_card",)
    ordering = ("bird_card__common_name", "id")
