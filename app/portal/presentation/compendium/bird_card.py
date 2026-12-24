"""Prepare graphical components from fully loaded bird card data."""

from dataclasses import dataclass

from ...services.compendium.bird_card_data import BirdCardData, PayableCostData
from .icons import (
    IconData,
    build_beak_icon,
    build_food_icon,
    build_habitat_icon,
    build_nest_icon,
)


@dataclass(frozen=True, slots=True)
class PaymentOptionPresentation:
    """One icon per unit of each resource paid together."""

    icons: tuple[IconData, ...]


@dataclass(frozen=True, slots=True)
class BirdCardPresentation:
    bird: BirdCardData
    habitat_icon: IconData
    payment_options: tuple[PaymentOptionPresentation, ...]
    nest_icon: IconData | None
    beak_icon: IconData


def build_payment_options(
    costs: tuple[PayableCostData, ...],
) -> tuple[PaymentOptionPresentation, ...]:
    """Keep each payment alternative separate, including explicit free options."""
    options = []
    for cost in costs:
        icons = []
        for resource, quantity in cost.resources:
            icons.extend([build_food_icon(resource)] * quantity)
        if not icons:
            icons.append(build_food_icon("Free"))
        options.append(PaymentOptionPresentation(icons=tuple(icons)))
    return tuple(options)


def build_bird_card_presentation(bird: BirdCardData) -> BirdCardPresentation:
    """Attach display components while retaining the original bird data."""
    return BirdCardPresentation(
        bird=bird,
        habitat_icon=build_habitat_icon(bird.habitats),
        payment_options=build_payment_options(bird.payable_costs),
        nest_icon=build_nest_icon(bird.nest_type),
        beak_icon=build_beak_icon(bird.beak_direction),
    )
