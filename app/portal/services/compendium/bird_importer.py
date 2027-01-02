"""Create birds and their dependent rows during a Compendium refresh."""

from django.db import DatabaseError

from ...models import (
    BirdCard,
    BirdCardGeographicRegion,
    BirdCardHabitat,
    BirdCardPowerCategory,
    PayableCost,
)
from .compendium_loader import EXTERNAL_REFERENCE_FIELDS


def bird_import_fields(record):
    """Copy a validated bird or hummingbird and normalize only its external references."""
    fields = record.copy()
    for key in EXTERNAL_REFERENCE_FIELDS:
        if fields[key] is None:
            fields[key] = ""
    return fields


def import_birds(records, references):
    """Use the coordinator's transaction and the current refresh's reference rows."""
    for record in records:
        try:
            _create_bird(record, references)
        except DatabaseError as exc:
            source = f"birds/{record['card_set']}.json"
            raise DatabaseError(f"{source}, record {record['code']!r}: {exc}") from exc


def _create_bird(record, references):
    fields = bird_import_fields(record)
    habitats = fields.pop("habitats")
    regions = fields.pop("geographic_regions")
    categories = fields.pop("power_categories")
    payments = fields.pop("payable_costs")

    fields["card_set"] = references["card_sets"][record["card_set"]]
    fields["power_color"] = references["power_colors"][record["power_color"]]
    if record["nest_type"] is not None:
        fields["nest_type"] = references["nest_types"][record["nest_type"]]
    bird = BirdCard.objects.create(**fields)

    BirdCardHabitat.objects.bulk_create([
        BirdCardHabitat(bird_card=bird, habitat=references["habitats"][code])
        for code in habitats
    ])
    BirdCardGeographicRegion.objects.bulk_create([
        BirdCardGeographicRegion(bird_card=bird, geographic_region=references["geographic_regions"][code])
        for code in regions
    ])
    BirdCardPowerCategory.objects.bulk_create([
        BirdCardPowerCategory(bird_card=bird, power_category=references["power_categories"][code])
        for code in categories
    ])
    # Model defaults supply zeros for omitted resources, including the free option {}.
    PayableCost.objects.bulk_create([
        PayableCost(bird_card=bird, **option) for option in payments
    ])
