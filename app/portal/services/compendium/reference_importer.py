"""Create Compendium reference rows and resolve their JSON codes in memory."""

from django.db import DatabaseError

from ...models import (
    CardSet,
    GeographicRegion,
    Habitat,
    HummingbirdBenefit,
    HummingbirdGroup,
    NestType,
    PowerCategory,
    PowerColor,
)


REFERENCE_MODELS = {
    "card_sets": CardSet,
    "power_colors": PowerColor,
    "nest_types": NestType,
    "habitats": Habitat,
    "geographic_regions": GeographicRegion,
    "power_categories": PowerCategory,
    "hummingbird_groups": HummingbirdGroup,
    "hummingbird_benefits": HummingbirdBenefit,
}


def import_references(references):
    """Insert validated records inside the coordinator's transaction."""
    lookups = {}
    for name, model in REFERENCE_MODELS.items():
        lookups[name] = {}
        for record in references[name]:
            fields = record.copy()
            code = fields["code"]
            if model not in (CardSet, GeographicRegion):
                del fields["code"]

            try:
                lookups[name][code] = model.objects.create(**fields)
            except DatabaseError as exc:
                raise DatabaseError(f"reference/{name}.json, record {code!r}: {exc}") from exc

    return lookups
