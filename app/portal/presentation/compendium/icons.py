"""Map Compendium attributes to static assets and accessible labels."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class IconData:
    """Use the label as fallback text when no asset is registered."""

    path: str | None
    label: str


FOOD_ICONS = {
    "Invertebrate": "invertebrate",
    "Seed": "seed",
    "Fish": "fish",
    "Fruit": "fruit",
    "Rodent": "rodent",
    "Nectar": "nectar",
    "Wild": "wild",
    "Free": "free",
}

HABITAT_ICONS = {
    frozenset({"Forest"}): "forest",
    frozenset({"Grassland"}): "grassland",
    frozenset({"Wetland"}): "wetland",
    frozenset({"Forest", "Grassland"}): "forest-grassland",
    frozenset({"Forest", "Wetland"}): "forest-wetland",
    frozenset({"Grassland", "Wetland"}): "grassland-wetland",
    frozenset({"Forest", "Grassland", "Wetland"}): "forest-grassland-wetland",
}

NEST_ICONS = {
    "Bowl": "bowl",
    "Cavity": "cavity",
    "Ground": "ground",
    "Platform": "platform",
    "Star": "star",
}

BEAK_ICONS = {
    "Left": "left",
    "Right": "right",
    "Left and Right": "both",
    "Neither": "neither",
}


def _icon(category: str, filename: str | None, label: str) -> IconData:
    path = None
    if filename is not None:
        path = f"portal/images/compendium/icons/{category}/{filename}.webp"
    return IconData(path=path, label=label)


def build_food_icon(resource: str) -> IconData:
    return _icon("food", FOOD_ICONS.get(resource), resource)


def build_habitat_icon(habitats: tuple[str, ...]) -> IconData:
    """Resolve the same combination regardless of database ordering."""
    key = frozenset(habitats)
    label = ", ".join(sorted(key)) or "No Habitat"
    return _icon("habitats", HABITAT_ICONS.get(key), label)


def build_nest_icon(nest_type: str | None) -> IconData | None:
    if nest_type is None:
        return None
    return _icon("nests", NEST_ICONS.get(nest_type), nest_type)


def build_beak_icon(direction: str) -> IconData:
    return _icon("beaks", BEAK_ICONS.get(direction), direction)


POWER_ICONS = {
    "Predator": _icon("powers", "predator", "Predator"),
    "Flocking": _icon("powers", "flocking", "Flocking"),
    "Bonus Card": _icon("powers", "bonus-cards", "Bonus Card"),
}

# Only registered tokens may resolve to static assets.
POWER_TEXT_ICONS = {
    "card": _icon("cards", "card", "Bird card"),
    "egg": _icon("components", "egg", "Egg"),
    "die": _icon("components", "die", "Food die"),
    "predator": POWER_ICONS["Predator"],
    "flocking": POWER_ICONS["Flocking"],
    "bonus_cards": POWER_ICONS["Bonus Card"],
    **{token: build_food_icon(label) for label, token in FOOD_ICONS.items()},
    **{token: build_nest_icon(label) for label, token in NEST_ICONS.items()},
    **{
        token: build_habitat_icon(tuple(habitats))
        for habitats, token in HABITAT_ICONS.items()
        if len(habitats) == 1
    },
}
