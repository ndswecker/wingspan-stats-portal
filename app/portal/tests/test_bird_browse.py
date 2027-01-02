import json
import re

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from portal.models import BirdCard
from portal.services.compendium.bird_importer import import_birds
from portal.services.compendium.bird_lookup import _reference_code, get_bird_filter_options
from portal.services.compendium.compendium_loader import load_compendium
from portal.services.compendium.reference_importer import import_references


DATA_DIRECTORY = settings.BASE_DIR.parent / "data" / "compendium"


class BrowseNavigationTests(SimpleTestCase):
    def test_compendium_links_to_browse_and_search(self):
        response = self.client.get(reverse("portal:compendium-home"))
        self.assertEqual(reverse("portal:bird-browse"), "/compendium/birds/")
        self.assertContains(response, 'href="/compendium/birds/"')
        self.assertContains(response, 'href="/compendium/birds/search/"')
        self.assertEqual(
            reverse("portal:bird-detail", kwargs={"code": "red-kite"}),
            "/compendium/birds/red-kite/",
        )


class BirdBrowseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        dataset = load_compendium(DATA_DIRECTORY)
        cls.references = dataset.references
        references = import_references(dataset.references)
        cls.kite = next(b for b in dataset.bird_cards if b["code"] == "red-kite")
        free = {
            **cls.kite,
            "code": "sample-free",
            "common_name": "A Sample",
            "card_set": "promoUS",
            "power_text": "",
            "power_categories": [],
            "wingspan_cm": None,
            "nest_type": None,
            "egg_capacity": 0,
            "victory_points": 0,
            "food_cost": 0,
            "payable_costs": [{}],
        }
        import_birds([cls.kite, free, {**free, "code": "another-free"}], references)

    def test_reference_identifiers_match_catalog(self):
        for group in ("habitats", "power_colors", "power_categories", "nest_types"):
            for record in self.references[group]:
                with self.subTest(group=group, name=record["name"]):
                    self.assertEqual(_reference_code(record["name"]), record["code"])

    def test_ordered_catalog_and_shared_labels(self):
        with self.assertNumQueries(4):
            catalog = get_bird_filter_options()
        self.assertEqual(
            [bird["code"] for bird in catalog["birds"]],
            ["another-free", "sample-free", "red-kite"],
        )
        self.assertEqual(catalog["editions"]["european"], "European Expansion")
        self.assertEqual(catalog["power_colors"]["white"]["activation_timing"], "When Played")

    def test_power_category_controls_and_full_labels(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'id="category-selection"', count=1)
        self.assertContains(response, 'id="category-options"', count=1)
        self.assertContains(response, 'name="category-mode" value="any" checked', count=1)
        self.assertContains(response, 'name="category-mode" value="all"', count=1)
        self.assertEqual(response.context["catalog"]["power_categories"], {
            "tucking": "Tucking",
            "alternative_payment": "Alternative Payment",
        })

    def test_filter_record_matches_source_without_profile_fields(self):
        excluded = {"flavor_text", "ebird_species_code", "macaulay_asset_id", "photographer"}
        expected = {k: v for k, v in self.kite.items() if k not in excluded}
        actual = get_bird_filter_options()["birds"][-1]
        self.assertEqual(len(actual), 19)
        for field in ("habitats", "power_categories"):
            self.assertCountEqual(actual.pop(field), expected.pop(field))
        self.assertEqual(actual, expected)

    def test_free_option_zero_values_and_missing_attributes(self):
        bird = get_bird_filter_options()["birds"][0]
        self.assertEqual(bird["card_set"], "promoUS")
        self.assertEqual(bird["payable_costs"], [{}])
        self.assertEqual(bird["power_categories"], [])
        self.assertEqual(bird["power_text"], "")
        self.assertIsNone(bird["wingspan_cm"])
        self.assertIsNone(bird["nest_type"])
        for key in ("egg_capacity", "victory_points", "food_cost"):
            self.assertEqual(bird[key], 0)

    def test_public_page_embeds_safe_json_without_photos(self):
        text = "Example </script> & <markup>"
        BirdCard.objects.filter(code="red-kite").update(power_text=text)
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertTemplateUsed(response, "portal/compendium/bird_browse.html")
        self.assertContains(response, 'id="bird-mini-card-template"')
        profile = reverse("portal:bird-detail", kwargs={"code": "__bird_code__"})
        self.assertContains(response, f'data-profile-url="{profile}"')
        self.assertContains(response, '<a class="bird-mini-name stretched-link"')
        self.assertNotContains(response, "cdn.download.ams.birds.cornell.edu")
        match = re.search(
            r'<script id="bird-catalog" type="application/json">(.*?)</script>',
            response.content.decode(),
        )
        self.assertIsNotNone(match)
        catalog = json.loads(match.group(1))
        self.assertEqual(len(catalog["birds"]), 3)
        self.assertEqual(catalog["birds"][-1]["power_text"], text)

    def test_search_precedes_filters_and_has_all_searchable_fields(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'type="search" id="bird-browse-search"', count=1)
        self.assertContains(response, 'for="bird-browse-search"', count=1)
        self.assertLess(
            response.content.index(b'id="bird-browse-search"'),
            response.content.index(b'aria-controls="bird-filters"'),
        )
        for bird in response.context["catalog"]["birds"]:
            for field in ("common_name", "scientific_name", "code", "power_text"):
                self.assertIsInstance(bird[field], str)

    def test_search_clear_button_and_summary_chip_start_hidden(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'id="clear-bird-search" aria-label="Clear search" hidden', count=1)
        self.assertContains(response, 'id="bird-search-chip" hidden', count=1)
        self.assertLess(
            response.content.index(b'id="active-bird-filters"'),
            response.content.index(b'id="bird-search-chip"'),
        )

    def test_filter_panel_and_summary(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertTemplateUsed(response, "portal/compendium/_bird_filters.html")
        for element in (
            "edition-options", "promo-options", "power-options", "bird-filter-option",
            "select-expansions", "select-promos", "active-bird-filters",
            "reset-bird-filters", "bird-filter-message", "bird-count", "bird-filter-count",
        ):
            with self.subTest(element=element):
                self.assertContains(response, f'id="{element}"', count=1)
        self.assertContains(response, 'aria-pressed="false"')
        self.assertContains(response, 'aria-live="polite"')
        self.assertNotContains(response, 'data-clear="editions"')
        self.assertNotContains(response, 'data-clear="powerColors"')

    def test_filter_groups_use_mobile_defaults_before_layout_initialization(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'class="bird-filter-top"', count=1)
        groups = re.findall(
            r'<details class="bird-filter-group"( open)?>\s*<summary>([^<]+) <span id="([^"]+)"></span></summary>',
            response.content.decode(),
        )
        self.assertEqual(groups, [
            ("", "Editions", "edition-selection"),
            (" open", "Bird Attributes", "attribute-selection"),
            ("", "Power Categories", "category-selection"),
            ("", "Numeric Ranges", "range-selection"),
        ])

    def test_filter_help_starts_collapsed_and_describes_icon_groups(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, '<details class="bird-filter-help">', count=1)
        self.assertContains(response, '<summary>Filter help</summary>', count=1)
        self.assertContains(response, 'aria-describedby="nest-guide"', count=1)
        self.assertContains(response, 'id="nest-guide"', count=1)
        self.assertContains(response, 'id="attribute-guide"', count=1)
        self.assertContains(response, 'aria-describedby="attribute-guide"', count=3)
        self.assertContains(response, "ONLY that set")

    def test_power_designation_controls(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'aria-label="Power designations"', count=1)
        self.assertContains(response, 'aria-describedby="designation-guide"', count=1)
        self.assertContains(response, 'id="designation-guide"', count=1)
        self.assertContains(response, 'data-designation="', count=3)
        for field, icon, label in (
            ("is_predator", "predator", "Predator"),
            ("is_flocking", "flocking", "Flocking"),
            ("has_bonus_card_power", "bonus-cards", "Bonus Card"),
        ):
            with self.subTest(field=field):
                self.assertContains(response, f'data-designation="{field}" aria-pressed="false"', count=1)
                self.assertContains(response, f'icons/powers/{icon}.webp" alt="{label}"', count=1)

    def test_nest_filter_controls(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'aria-label="Nest type"')
        self.assertContains(response, 'data-nest="', count=6)
        for nest in ("bowl", "cavity", "ground", "platform", "star", "none"):
            with self.subTest(nest=nest):
                self.assertContains(response, f'data-nest="{nest}" aria-pressed="false"', count=1)
                if nest != "none":
                    self.assertContains(response, f"icons/nests/{nest}.webp", count=1)
        self.assertContains(response, 'icons/food/free.webp" alt="No nest"')

    def test_beak_filter_controls(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'aria-label="Beak direction"')
        self.assertContains(response, 'data-beak="', count=3)
        positions = []
        for direction in ("right", "left", "neither"):
            selector = f'data-beak="{direction}" aria-pressed="false"'
            self.assertContains(response, selector, count=1)
            self.assertContains(response, f"icons/beaks/{direction}.webp")
            positions.append(response.content.index(selector.encode()))
        self.assertEqual(positions, sorted(positions))

    def test_habitat_filter_controls(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertNotContains(response, 'data-clear="habitats"')
        self.assertContains(response, 'role="group" aria-label="Habitat"')
        self.assertContains(response, 'data-habitat="', count=3)
        for habitat in ("forest", "grassland", "wetland"):
            with self.subTest(habitat=habitat):
                self.assertContains(response, f'data-habitat="{habitat}" aria-pressed="false"')
                self.assertContains(response, f"icons/habitats/{habitat}.webp")
        self.assertNotContains(response, 'name="habitat-mode"')

    def test_food_filter_controls(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertNotContains(response, 'data-clear="foods"')
        self.assertContains(response, 'role="group" aria-label="Food types"')
        self.assertContains(response, 'data-food="', count=8)
        for food in ("invertebrate", "seed", "fruit", "fish", "rodent", "nectar", "wild", "none"):
            with self.subTest(food=food):
                self.assertContains(response, f'data-food="{food}" aria-pressed="false"', count=1)
                if food != "none":
                    self.assertContains(response, f"icons/food/{food}.webp", count=1)
        self.assertContains(response, 'icons/food/free.webp" alt="No food"')

    def test_numeric_filter_controls(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertTemplateUsed(response, "portal/compendium/_range_filter.html", count=4)
        for key in ("victory_points", "egg_capacity", "resource_cost", "wingspan_cm"):
            with self.subTest(key=key):
                self.assertContains(response, f'data-range="{key}"', count=1)
                self.assertContains(response, f'id="{key}-error"', count=1)
        self.assertContains(response, 'type="range"', count=8)
        self.assertContains(response, 'type="number"', count=8)
        self.assertContains(response, 'id="include-wildcards"', count=1)
        self.assertContains(response, 'id="only-wildcards"', count=1)

    def test_wingspan_bonus_presets(self):
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, 'aria-label="Bonus card wingspans"', count=1)
        self.assertContains(response, 'data-max="30">Passerine Specialist (≤ 30 cm)', count=1)
        self.assertContains(response, 'data-min="66">Large Bird Specialist (&gt; 65 cm)', count=1)

    def test_embedded_catalog_supplies_labels_for_all_filter_choices(self):
        response = self.client.get(reverse("portal:bird-browse"))
        catalog = response.context["catalog"]
        self.assertEqual(set(catalog["editions"]), {"european", "promoUS"})
        self.assertEqual(catalog["editions"]["promoUS"], "Birds of the United States")
        self.assertEqual(catalog["power_colors"], {
            "white": {"name": "White", "activation_timing": "When Played"},
        })

    def test_empty_catalog(self):
        BirdCard.objects.all().delete()
        response = self.client.get(reverse("portal:bird-browse"))
        self.assertContains(response, "No birds are available")
        self.assertNotContains(response, "bird_browse.js")
        self.assertNotContains(response, 'id="bird-filters"')
