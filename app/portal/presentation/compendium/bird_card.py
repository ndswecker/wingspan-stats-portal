"""Prepare graphical components from fully loaded bird card data."""

from dataclasses import dataclass

from ...services.compendium.bird_card_data import BirdCardData, PayableCostData
from .icons import (
    POWER_ICONS,
    IconData,
    build_beak_icon,
    build_food_icon,
    build_habitat_icon,
    build_nest_icon,
)
from .power_text import PowerSegment, parse_power_text


@dataclass(frozen=True, slots=True)
class PaymentOptionPresentation:
    """One icon per unit of each resource paid together."""

    icons: tuple[IconData, ...]


@dataclass(frozen=True, slots=True)
class BirdPhotograph:
    image_url: str
    asset_url: str
    photographer: str


@dataclass(frozen=True, slots=True)
class BirdCardPresentation:
    bird: BirdCardData
    photograph: BirdPhotograph | None
    ebird_url: str | None
    habitat_icon: IconData
    payment_options: tuple[PaymentOptionPresentation, ...]
    has_alternative_payment: bool
    nest_icon: IconData | None
    beak_icon: IconData
    power_icons: tuple[IconData, ...]
    power_segments: tuple[PowerSegment, ...]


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
    photograph = None
    if bird.macaulay_asset_id and bird.photographer:
        asset_id = bird.macaulay_asset_id
        photograph = BirdPhotograph(
            image_url=f"https://cdn.download.ams.birds.cornell.edu/api/v2/asset/{asset_id}/480",
            asset_url=f"https://macaulaylibrary.org/asset/{asset_id}",
            photographer=bird.photographer,
        )

    ebird_url = None
    if bird.ebird_species_code:
        ebird_url = f"https://ebird.org/species/{bird.ebird_species_code}"

    # Card substitutions belong to the power text. Keep each ordinary food
    # alternative (including a free payment) intact in the header.
    standard_costs = tuple(
        cost for cost in bird.payable_costs
        if not cost.card_in_hand and not cost.card_on_board
    )

    return BirdCardPresentation(
        bird=bird,
        photograph=photograph,
        ebird_url=ebird_url,
        habitat_icon=build_habitat_icon(bird.habitats),
        payment_options=build_payment_options(standard_costs),
        has_alternative_payment=len(standard_costs) < len(bird.payable_costs),
        nest_icon=build_nest_icon(bird.nest_type),
        beak_icon=build_beak_icon(bird.beak_direction),
        power_icons=tuple(POWER_ICONS[label] for label in bird.designations),
        power_segments=parse_power_text(bird.power_text),
    )
