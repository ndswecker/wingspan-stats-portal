"""Create bonus cards, hummingbird cards, and round goals during a refresh."""

from django.db import DatabaseError

from ...models import BonusCard, HummingbirdCard, RoundGoal
from .bird_importer import bird_import_fields
from .compendium_loader import CompendiumDataset


def import_cards(dataset: CompendiumDataset, references):
    """Resolve foreign keys without changing the validated dataset."""
    for record in dataset.bonus_cards:
        fields = record.copy()
        fields["card_set"] = references["card_sets"][record["card_set"]]
        _create(BonusCard, "bonus_cards.json", fields)

    for record in dataset.hummingbird_cards:
        fields = bird_import_fields(record)
        group = record["hummingbird_group"]
        benefit = record["hummingbird_benefit"]
        fields["hummingbird_group"] = references["hummingbird_groups"][group]
        fields["hummingbird_benefit"] = references["hummingbird_benefits"][benefit]
        _create(HummingbirdCard, "hummingbird_cards.json", fields)

    for record in dataset.round_goals:
        fields = record.copy()
        fields["card_set"] = references["card_sets"][record["card_set"]]
        _create(RoundGoal, "round_goals.json", fields)


def _create(model, source, fields):
    try:
        model.objects.create(**fields)
    except DatabaseError as exc:
        raise DatabaseError(f"{source}, record {fields['code']!r}: {exc}") from exc
