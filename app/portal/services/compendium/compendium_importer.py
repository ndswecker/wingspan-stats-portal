"""Coordinate a complete, atomic replacement of the Compendium dataset."""

from pathlib import Path

from django.db import transaction

from ...models import (
    BirdCard,
    BirdCardGeographicRegion,
    BirdCardHabitat,
    BirdCardPowerCategory,
    BonusCard,
    HummingbirdCard,
    PayableCost,
    RoundGoal,
)
from .bird_importer import import_birds
from .card_importer import import_cards
from .compendium_loader import CompendiumDataset, load_compendium
from .reference_importer import REFERENCE_MODELS, import_references


class IncompleteRefreshError(RuntimeError):
    """The refreshed tables do not contain the complete validated dataset."""


def _clear_compendium():
    # Bird deletion cascades to habitat, region and power category links and payments.
    for model in (BirdCard, BonusCard, HummingbirdCard, RoundGoal):
        model.objects.all().delete()

    # The four primary models protect their reference rows from deletion.
    for model in REFERENCE_MODELS.values():
        model.objects.all().delete()


def _verify_counts(dataset: CompendiumDataset) -> dict[str, int]:
    birds = dataset.bird_cards
    expected = {
        model: len(dataset.references[name])
        for name, model in REFERENCE_MODELS.items()
    }
    expected.update({
        BirdCard: len(birds),
        BirdCardHabitat: sum(len(bird["habitats"]) for bird in birds),
        BirdCardGeographicRegion: sum(len(bird["geographic_regions"]) for bird in birds),
        BirdCardPowerCategory: sum(len(bird["power_categories"]) for bird in birds),
        PayableCost: sum(len(bird["payable_costs"]) for bird in birds),
        BonusCard: len(dataset.bonus_cards),
        HummingbirdCard: len(dataset.hummingbird_cards),
        RoundGoal: len(dataset.round_goals),
    })

    counts = {}
    for model, required in expected.items():
        actual = model.objects.count()
        if actual != required:
            raise IncompleteRefreshError(
                f"{model.__name__}: expected {required} rows, found {actual}."
            )
        counts[model.__name__] = actual
    return counts


def import_compendium(*, data_directory: Path) -> dict[str, int]:
    """Validate first, then replace all Compendium rows in one transaction."""
    dataset = load_compendium(data_directory)
    with transaction.atomic():
        _clear_compendium()
        references = import_references(dataset.references)
        import_birds(dataset.bird_cards, references)
        import_cards(dataset, references)
        counts = _verify_counts(dataset)
    return counts
