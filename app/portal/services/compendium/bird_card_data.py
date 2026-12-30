from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PayableCostData:
    invertebrate: int
    seed: int
    fish: int
    fruit: int
    rodent: int
    nectar: int
    wild: int
    card_in_hand: int
    card_on_board: int

    @property
    def resources(self) -> tuple[tuple[str, int], ...]:
        """Return the resources paid together in this option, in display order."""
        quantities = (
            ("Invertebrate", self.invertebrate),
            ("Seed", self.seed),
            ("Fish", self.fish),
            ("Fruit", self.fruit),
            ("Rodent", self.rodent),
            ("Nectar", self.nectar),
            ("Wild", self.wild),
            ("Card in Hand", self.card_in_hand),
            ("Bird on Board", self.card_on_board),
        )
        return tuple(
            (name, quantity) for name, quantity in quantities if quantity > 0
        )

    @property
    def display(self) -> str:
        resources = self.resources
        if not resources:
            return "Free"
        return " + ".join(f"{quantity} {name}" for name, quantity in resources)


@dataclass(frozen=True, slots=True)
class BirdCardData:
    code: str
    common_name: str
    scientific_name: str
    card_set: str
    card_set_code: str
    ebird_species_code: str
    macaulay_asset_id: str
    photographer: str

    wingspan_cm: int | None
    beak_left: bool
    beak_right: bool

    victory_points: int
    egg_capacity: int
    nest_type: str | None
    habitats: tuple[str, ...]
    food_cost: int
    payable_costs: tuple[PayableCostData, ...]

    power_color: str
    activation_timing: str
    power_text: str
    power_categories: tuple[str, ...]
    is_predator: bool
    is_flocking: bool
    has_bonus_card_power: bool
    flavor_text: str

    @property
    def wingspan_display(self) -> str:
        if self.wingspan_cm is None:
            return "*"
        return f"{self.wingspan_cm} cm"

    @property
    def beak_direction(self) -> str:
        if self.beak_left and self.beak_right:
            return "Left and Right"
        if self.beak_left:
            return "Left"
        if self.beak_right:
            return "Right"
        return "Neither"

    @property
    def nest_type_display(self) -> str:
        return self.nest_type or "No Nest"

    @property
    def designations(self) -> tuple[str, ...]:
        labels = []
        if self.is_predator:
            labels.append("Predator")
        if self.is_flocking:
            labels.append("Flocking")
        if self.has_bonus_card_power:
            labels.append("Bonus Card")
        return tuple(labels)

    @property
    def payable_costs_display(self) -> str:
        return " OR ".join(cost.display for cost in self.payable_costs)
