import json
from io import StringIO
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase

from portal.services.compendium.compendium_loader import (
    CompendiumValidationError,
    load_compendium,
)


class CompendiumLoaderTests(SimpleTestCase):
    """Exercise the command and loader without allowing database queries."""

    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.base_dir = root / "app"
        self.directory = copytree(
            settings.BASE_DIR.parent / "data" / "compendium",
            root / "data" / "compendium",
        )
        self.core = self.directory / "birds" / "core.json"

    def test_complete_dataset(self):
        dataset = load_compendium(self.directory)
        self.assertEqual(len(dataset.references), 7)
        birds = {bird["code"]: bird for bird in dataset.bird_cards}
        self.assertEqual(birds["turkey-vulture"]["payable_costs"], [{}])
        self.assertIsNone(birds["emu"]["wingspan_cm"])
        self.assertIn({"card_on_board": 1}, birds["red-kite"]["payable_costs"])
        self.assertEqual(birds["american-woodcock"]["power_categories"], [])

    def test_external_references_on_both_card_types(self):
        for path, collection in (
            (self.core, "bird_cards"),
            (self.directory / "hummingbird_cards.json", "hummingbird_cards"),
        ):
            records = json.loads(path.read_text(encoding="utf-8"))
            for bird, species, asset in zip(
                records, [None, "willet1", None, "amerob"], [None, None, "123", "456"]
            ):
                bird.update(
                    ebird_species_code=species,
                    macaulay_asset_id=asset,
                    photographer="Légaré-Vézina" if asset else None,
                )
            path.write_text(json.dumps(records), encoding="utf-8")
            loaded = getattr(load_compendium(self.directory), collection)
            by_code = {bird["code"]: bird for bird in loaded}
            for bird in records[:4]:
                self.assertEqual(by_code[bird["code"]], bird)

    def test_invalid_external_references_on_both_card_types(self):
        cases = [
            ({"ebird_species_code": "../bad"}, "ebird_species_code"),
            ({"ebird_species_code": "a" * 31}, "ebird_species_code"),
            ({"macaulay_asset_id": 123}, "macaulay_asset_id"),
            ({"macaulay_asset_id": "１２３", "photographer": "Lee"}, "ASCII digits"),
            ({"macaulay_asset_id": "123"}, "both"),
            ({"photographer": "Lee"}, "both"),
            ({"photographer": "  "}, "blank text"),
            ({"photographer": "a" * 256}, "exceeds"),
            ({"photograph": {}}, "unexpected fields"),
        ]
        for path in (self.core, self.directory / "hummingbird_cards.json"):
            original = path.read_text(encoding="utf-8")
            bird = json.loads(original)[0]
            bird.update(ebird_species_code=None, macaulay_asset_id=None, photographer=None)
            for changes, error in cases:
                with self.subTest(path=path.name, changes=changes):
                    path.write_text(json.dumps([{**bird, **changes}]), encoding="utf-8")
                    with self.assertRaisesRegex(CompendiumValidationError, error):
                        load_compendium(self.directory)
            del bird["photographer"]
            path.write_text(json.dumps([bird]), encoding="utf-8")
            with self.assertRaisesRegex(CompendiumValidationError, "missing fields: photographer"):
                load_compendium(self.directory)
            path.write_text(original, encoding="utf-8")

    def test_command_reports_missing_file(self):
        (self.directory / "round_goals.json").unlink()
        output = StringIO()
        with self.settings(BASE_DIR=self.base_dir):
            with self.assertRaisesRegex(CommandError, r"validation failed: .*round_goals\.json"):
                call_command("import_compendium", stdout=output)
        self.assertNotIn("Records imported", output.getvalue())
        self.assertNotIn("successfully", output.getvalue())

    def test_invalid_json_files(self):
        path = self.directory / "reference" / "card_sets.json"
        for contents in (b"", b"[]", b"{}", b"[null]", b"[", b"\xff", b'[{"a":1,"a":2}]'):
            with self.subTest(contents=contents):
                path.write_bytes(contents)
                with self.assertRaisesRegex(CompendiumValidationError, "card_sets.json"):
                    load_compendium(self.directory)

    def test_case_sensitive_bird_file_discovery(self):
        path = self.directory / "birds" / "promoUK.json"
        path.rename(path.with_name("promouk.json"))
        with self.assertRaisesRegex(CompendiumValidationError, "promoUK.json.*promouk.json"):
            load_compendium(self.directory)

    def test_duplicate_reference_name(self):
        path = self.directory / "reference" / "habitats.json"
        records = json.loads(path.read_text(encoding="utf-8"))
        records[1]["name"] = records[0]["name"]
        path.write_text(json.dumps(records), encoding="utf-8")
        with self.assertRaisesRegex(CompendiumValidationError, "habitats.json.*duplicate reference name"):
            load_compendium(self.directory)

    def test_invalid_primary_records(self):
        cases = [
            ("bonus_cards", {"is_automa": 0}, "is_automa"),
            ("round_goals", {"code": "invalid_slug"}, "kebab-case"),
            ("hummingbird_cards", {"hummingbird_group": "missing"}, "hummingbird_group"),
        ]
        for name, changes, message in cases:
            with self.subTest(dataset=name):
                path = self.directory / f"{name}.json"
                original = path.read_bytes()
                record = json.loads(original)[0]
                path.write_text(json.dumps([{**record, **changes}]), encoding="utf-8")
                with self.assertRaisesRegex(CompendiumValidationError, f"{name}.json.*{message}"):
                    load_compendium(self.directory)
                path.write_bytes(original)

    def test_duplicate_bird_code_across_sets(self):
        asia = self.directory / "birds" / "asia.json"
        bird = json.loads(asia.read_text(encoding="utf-8"))[0]
        bird["code"] = "american-robin"
        asia.write_text(json.dumps([bird]), encoding="utf-8")
        with self.assertRaisesRegex(CompendiumValidationError, "duplicate code.*american-robin"):
            load_compendium(self.directory)

    def test_invalid_bird_records(self):
        robin = next(
            bird for bird in json.loads(self.core.read_text(encoding="utf-8"))
            if bird["code"] == "american-robin"
        )
        cases = [
            ("card_set", "asia"),
            ("power_color", "missing"),
            ("nest_type", "missing"),
            ("egg_capacity", True),
            ("beak_left", 1),
            ("food_cost", None),
            ("habitats", []),
            ("habitats", ["forest", "forest"]),
            ("power_categories", ["unknown"]),
            ("power_categories", ["tucking", "tucking"]),
            ("payable_costs", []),
            ("payable_costs", [{}]),
            ("payable_costs", [{"seed": True}]),
            ("payable_costs", [{"seed": 0}]),
            ("payable_costs", [{"unknown": 1}]),
            ("payable_costs", [{"seed": 1, "fish": 1}, {"fish": 1, "seed": 1}]),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                record = {**robin, field: value}
                self.core.write_text(json.dumps([record]), encoding="utf-8")
                message = rf"core.json, record 1 .*american-robin.*{field}"
                with self.assertRaisesRegex(CompendiumValidationError, message):
                    load_compendium(self.directory)
