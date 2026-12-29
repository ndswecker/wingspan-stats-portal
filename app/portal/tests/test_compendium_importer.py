from copy import deepcopy
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import DatabaseError, IntegrityError, transaction
from django.test import SimpleTestCase, TestCase

from portal.models import (
    BirdCard,
    BirdCardHabitat,
    BirdCardPowerCategory,
    BonusCard,
    CardSet,
    HummingbirdCard,
    PayableCost,
    Player,
    RoundGoal,
)
from portal.services.compendium.compendium_importer import (
    IncompleteRefreshError,
    import_compendium,
)
from portal.services.compendium.compendium_loader import (
    CompendiumValidationError,
    PAYMENT_FIELDS,
    load_compendium,
)
from portal.services.compendium.reference_importer import (
    REFERENCE_MODELS,
    import_references,
)


DATA_DIRECTORY = settings.BASE_DIR.parent / "data" / "compendium"
COMPENDIUM_MODELS = (
    *REFERENCE_MODELS.values(), BirdCard, BirdCardHabitat, BirdCardPowerCategory,
    PayableCost, BonusCard, HummingbirdCard, RoundGoal,
)


class CompendiumPreflightTests(SimpleTestCase):
    def test_missing_files_fail_before_database_access(self):
        with TemporaryDirectory() as directory:
            with self.assertRaises(CompendiumValidationError):
                import_compendium(data_directory=Path(directory))


class CompendiumImporterTests(TestCase):
    def test_command_replaces_compendium_and_reports_saved_counts(self):
        player = Player.objects.create(name="Existing Player", handle="existing_player")
        CardSet.objects.create(code="obsolete", name="Obsolete")
        output = StringIO()

        call_command("import_compendium", stdout=output, no_color=True)

        self.assertFalse(CardSet.objects.filter(code="obsolete").exists())
        self.assertTrue(Player.objects.filter(pk=player.pk, handle=player.handle).exists())
        self.assertTrue(BirdCard.objects.filter(code="american-robin").exists())
        counts = {model.__name__: model.objects.count() for model in COMPENDIUM_MODELS}
        lines = output.getvalue().splitlines()
        self.assertEqual(len(counts), 14)
        self.assertCountEqual(
            lines[lines.index("Records imported by table:") + 1:-2],
            [f"  {name}: {count}" for name, count in counts.items()],
        )
        self.assertEqual(lines[-2], f"Total records imported: {sum(counts.values())}")
        self.assertEqual(lines[-1], "Compendium import completed successfully.")

    def test_references_preserve_source_and_resolve_to_saved_instances(self):
        source = load_compendium(DATA_DIRECTORY).references
        original = deepcopy(source)
        lookups = import_references(source)

        self.assertEqual(source, original)
        self.assertEqual(lookups.keys(), source.keys())
        for name, records in source.items():
            model = REFERENCE_MODELS[name]
            saved = model.objects.in_bulk()
            self.assertEqual(len(saved), len(records))
            self.assertEqual(set(lookups[name]), {row["code"] for row in records})
            for row in records:
                instance = lookups[name][row["code"]]
                self.assertEqual(saved[instance.pk], instance)
                for field, value in row.items():
                    if field != "code" or model is CardSet:
                        self.assertEqual(getattr(saved[instance.pk], field), value)

    def test_complete_refresh_replaces_existing_content_and_relationships(self):
        dataset = load_compendium(DATA_DIRECTORY)
        original = deepcopy(dataset)
        with patch(
            "portal.services.compendium.compendium_importer.load_compendium",
            return_value=dataset,
        ):
            first = import_compendium(data_directory=DATA_DIRECTORY)
            self.assertEqual(dataset, original)
            BirdCard.objects.filter(code="american-robin").update(common_name="Edited")
            BirdCardHabitat.objects.filter(bird_card__code="american-robin").delete()
            CardSet.objects.create(code="obsolete", name="Obsolete")
            second = import_compendium(data_directory=DATA_DIRECTORY)

        self.assertEqual(dataset, original)
        self.assertEqual(first, second)
        self.assertEqual(len(second), 14)
        self.assertEqual(second["BirdCard"], len(dataset.bird_cards))
        self.assertFalse(CardSet.objects.filter(code="obsolete").exists())

        robin = BirdCard.objects.get(code="american-robin")
        self.assertEqual(robin.common_name, "American Robin")
        self.assertEqual(robin.card_set.code, "core")
        self.assertEqual(robin.power_color.name, "Brown")
        self.assertEqual(robin.nest_type.name, "Bowl")
        self.assertCountEqual(robin.habitats.values_list("name", flat=True), ["Forest", "Grassland"])
        self.assertCountEqual(
            robin.power_categories.values_list("name", flat=True), ["Tucking", "Drawing Cards"]
        )
        self.assertIsNone(BirdCard.objects.get(code="common-cuckoo").nest_type_id)
        self.assertIsNone(BirdCard.objects.get(code="emu").wingspan_cm)
        self.assertFalse(BirdCard.objects.get(code="american-woodcock").power_categories.exists())

        birds = {record["code"]: record for record in dataset.bird_cards}
        for code in ("turkey-vulture", "american-robin", "red-kite", "eastern-imperial-eagle"):
            with self.subTest(code=code):
                payments = PayableCost.objects.filter(bird_card__code=code)
                self.assertCountEqual(
                    payments.values_list(*PAYMENT_FIELDS),
                    [
                        tuple(option.get(key, 0) for key in PAYMENT_FIELDS)
                        for option in birds[code]["payable_costs"]
                    ],
                )

        bonus = BonusCard.objects.get(code="autwitcher")
        self.assertTrue(bonus.is_automa)
        self.assertEqual(bonus.card_set.code, "european")
        self.assertEqual(bonus.scoring_text, bonus.condition)
        hummingbird = HummingbirdCard.objects.get(code="amethyst-woodstar")
        self.assertEqual(hummingbird.hummingbird_group.name, "Bees & Mountaingems")
        self.assertEqual(hummingbird.hummingbird_benefit.name, "Nectar")
        goal = RoundGoal.objects.get(code="forest-birds")
        self.assertEqual(goal.title, "[bird] in [forest]")
        self.assertEqual(goal.card_set.code, "core")

    def test_external_references_survive_refresh_and_can_be_cleared(self):
        dataset = load_compendium(DATA_DIRECTORY)
        dataset.bird_cards = dataset.bird_cards[:2]
        dataset.hummingbird_cards = dataset.hummingbird_cards[:2]
        groups = (
            (BirdCard, dataset.bird_cards),
            (HummingbirdCard, dataset.hummingbird_cards),
        )
        for _, records in groups:
            records[1]["ebird_species_code"] = None

        with patch(
            "portal.services.compendium.compendium_importer.load_compendium",
            return_value=dataset,
        ):
            for asset, credit in (("00123", "Légaré-Vézina"), (None, None)):
                for _, records in groups:
                    for record in records:
                        record.update(macaulay_asset_id=asset, photographer=credit)
                original = deepcopy(dataset)
                import_compendium(data_directory=DATA_DIRECTORY)
                self.assertEqual(dataset, original)
                for model, records in groups:
                    for record in records:
                        saved = model.objects.get(code=record["code"])
                        self.assertEqual(saved.ebird_species_code, record["ebird_species_code"] or "")
                        self.assertEqual(saved.macaulay_asset_id, asset or "")
                        self.assertEqual(saved.photographer, credit or "")

        for model, records in groups:
            for change in ({"macaulay_asset_id": "123"}, {"photographer": "Lee"}):
                with self.subTest(model=model, change=change):
                    with self.assertRaises(IntegrityError), transaction.atomic():
                        model.objects.filter(code=records[0]["code"]).update(**change)

    def test_incomplete_refresh_restores_all_tables(self):
        refs = import_references(load_compendium(DATA_DIRECTORY).references)
        core = refs["card_sets"]["core"]
        bird = BirdCard.objects.create(
            code="existing-bird", common_name="Existing Bird", scientific_name="Example",
            card_set=core, power_color=refs["power_colors"]["brown"],
            nest_type=refs["nest_types"]["bowl"], egg_capacity=2, victory_points=1,
            food_cost=1, power_text="Tuck a card.", flavor_text="Example",
        )
        bird.habitats.add(refs["habitats"]["forest"])
        bird.power_categories.add(refs["power_categories"]["tucking"])
        PayableCost.objects.create(bird_card=bird, seed=1)
        BonusCard.objects.create(code="bonus", card_set=core, name="Bonus", condition="Birds")
        RoundGoal.objects.create(code="goal", card_set=core, title="Goal", description="Birds")
        HummingbirdCard.objects.create(
            code="hummingbird", common_name="Hummingbird", scientific_name="Example",
            hummingbird_group=refs["hummingbird_groups"]["mangoes"],
            hummingbird_benefit=refs["hummingbird_benefits"]["egg"],
        )

        before = {
            model: list(model.objects.order_by("pk").values()) for model in COMPENDIUM_MODELS
        }
        output = StringIO()
        # Simulate a silent omission at the very end of an otherwise valid import.
        with patch.object(RoundGoal.objects, "create", return_value=None):
            with self.assertRaisesRegex(CommandError, "rolled back: RoundGoal") as error:
                call_command("import_compendium", stdout=output)
        self.assertIsInstance(error.exception.__cause__, IncompleteRefreshError)
        self.assertNotIn("Records imported", output.getvalue())
        self.assertNotIn("successfully", output.getvalue())
        for model, rows in before.items():
            self.assertEqual(list(model.objects.order_by("pk").values()), rows)

    def test_payment_failure_reports_bird_and_rolls_back(self):
        old = CardSet.objects.create(code="old", name="Existing set")
        output = StringIO()
        with patch.object(PayableCost.objects, "bulk_create", side_effect=DatabaseError("failed")):
            message = r"database import failed: birds/\w+\.json, record '[a-z0-9-]+': failed"
            with self.assertRaisesRegex(CommandError, message) as error:
                call_command("import_compendium", stdout=output)
        self.assertIsInstance(error.exception.__cause__, DatabaseError)
        self.assertNotIn("Records imported", output.getvalue())
        self.assertNotIn("successfully", output.getvalue())
        self.assertEqual(CardSet.objects.get(), old)
        self.assertFalse(BirdCard.objects.exists())

    def test_reference_failure_reports_source_and_rolls_back(self):
        old = CardSet.objects.create(code="old", name="Existing set")
        with patch.object(
            REFERENCE_MODELS["power_colors"].objects, "create", side_effect=DatabaseError("failed")
        ):
            with self.assertRaisesRegex(DatabaseError, r"reference/power_colors.json, record"):
                import_compendium(data_directory=DATA_DIRECTORY)
        self.assertEqual(CardSet.objects.get(), old)
