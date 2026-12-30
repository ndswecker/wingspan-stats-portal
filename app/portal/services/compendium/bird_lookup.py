"""Retrieve Compendium bird cards and lightweight search options."""

from django.db.models import Prefetch, QuerySet

from ...models import BirdCard, Habitat, PayableCost, PowerCategory
from .bird_card_data import BirdCardData, PayableCostData


def get_bird_card(*, code: str) -> BirdCardData:
    """Return one card or raise BirdCard.DoesNotExist for an unknown code."""
    bird = _bird_card_queryset().get(code=code)
    return _build_bird_card(bird)


def get_bird_cards(*, codes: list[str]) -> tuple[BirdCardData, ...]:
    """Return each card once, in order of first occurrence.

    Raise BirdCard.DoesNotExist listing all unknown codes.
    """
    if not codes:
        return ()

    unique_codes = list(dict.fromkeys(codes))
    birds_by_code = {
        bird.code: bird
        for bird in _bird_card_queryset().filter(code__in=unique_codes)
    }
    missing_codes = [code for code in unique_codes if code not in birds_by_code]
    if missing_codes:
        raise BirdCard.DoesNotExist(
            f"Unknown bird codes: {', '.join(missing_codes)}"
        )

    return tuple(_build_bird_card(birds_by_code[code]) for code in unique_codes)


def get_all_bird_cards() -> tuple[BirdCardData, ...]:
    """Return all bird cards ordered by common name, breaking ties by code."""
    birds = _bird_card_queryset().order_by("common_name", "code")
    return tuple(_build_bird_card(bird) for bird in birds)


def get_bird_search_options() -> list[dict[str, str]]:
    """Return permanent codes and common names for client-side search."""
    return list(
        BirdCard.objects.order_by("common_name", "code").values(
            "code",
            "common_name",
        )
    )


def _bird_card_queryset() -> QuerySet[BirdCard]:
    """Load profile relationships in consistent order for single and bulk lookups."""
    return BirdCard.objects.select_related(
        "card_set",
        "power_color",
        "nest_type",
    ).prefetch_related(
        Prefetch("habitats", queryset=Habitat.objects.order_by("pk")),
        Prefetch("power_categories", queryset=PowerCategory.objects.order_by("pk")),
        Prefetch("payable_costs", queryset=PayableCost.objects.order_by("pk")),
    )


def _build_payable_cost(cost: PayableCost) -> PayableCostData:
    """Preserve one complete payment option, including an all-zero free option."""
    return PayableCostData(
        invertebrate=cost.invertebrate,
        seed=cost.seed,
        fish=cost.fish,
        fruit=cost.fruit,
        rodent=cost.rodent,
        nectar=cost.nectar,
        wild=cost.wild,
        card_in_hand=cost.card_in_hand,
        card_on_board=cost.card_on_board,
    )


def _build_bird_card(bird: BirdCard) -> BirdCardData:
    """Build a card from a bird with its profile relationships already loaded."""
    return BirdCardData(
        code=bird.code,
        common_name=bird.common_name,
        scientific_name=bird.scientific_name,
        card_set=bird.card_set.name,
        card_set_code=bird.card_set.code,
        ebird_species_code=bird.ebird_species_code,
        macaulay_asset_id=bird.macaulay_asset_id,
        photographer=bird.photographer,
        wingspan_cm=bird.wingspan_cm,
        beak_left=bird.beak_left,
        beak_right=bird.beak_right,
        victory_points=bird.victory_points,
        egg_capacity=bird.egg_capacity,
        nest_type=bird.nest_type.name if bird.nest_type is not None else None,
        habitats=tuple(habitat.name for habitat in bird.habitats.all()),
        food_cost=bird.food_cost,
        payable_costs=tuple(
            _build_payable_cost(cost) for cost in bird.payable_costs.all()
        ),
        power_color=bird.power_color.name,
        activation_timing=bird.power_color.activation_timing,
        power_text=bird.power_text,
        power_categories=tuple(
            category.name for category in bird.power_categories.all()
        ),
        is_predator=bird.is_predator,
        is_flocking=bird.is_flocking,
        has_bonus_card_power=bird.has_bonus_card_power,
        flavor_text=bird.flavor_text,
    )
