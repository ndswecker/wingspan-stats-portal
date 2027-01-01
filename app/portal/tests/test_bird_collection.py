from unittest.mock import patch

from django.conf import settings
from django.test import Client, TestCase
from django.urls import reverse

from portal.models import BirdCard
from portal.services.compendium.bird_importer import import_birds
from portal.services.compendium.bird_lookup import get_bird_cards
from portal.services.compendium.compendium_loader import load_compendium
from portal.services.compendium.reference_importer import import_references


class BirdCollectionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        dataset = load_compendium(settings.BASE_DIR.parent / "data" / "compendium")
        references = import_references(dataset.references)
        core = [bird for bird in dataset.bird_cards if bird["card_set"] == "core"]
        kite = next(bird for bird in dataset.bird_cards if bird["code"] == "red-kite")
        import_birds([*core, kite], references)
        cls.codes = [bird["code"] for bird in reversed(core)]
        cls.url = reverse("portal:bird-collection")

    def test_collection_marks_board_replacement_without_listing_it_in_header(self):
        response = self.client.post(self.url, {"codes": ["red-kite"], "page": 1})
        self.assertContains(response, 'class="bird-card-payment-marker"', count=1)
        self.assertContains(response, 'alt="Rodent"')
        self.assertContains(response, 'alt="Wild"')
        self.assertNotContains(response, "Bird on Board")

    def test_post_only_and_csrf_protected(self):
        self.assertEqual(self.url, "/compendium/birds/details/")
        self.assertEqual(self.client.get(self.url).status_code, 405)
        client = Client(enforce_csrf_checks=True)
        data = {"codes": ["red-kite"], "page": 1}
        self.assertEqual(client.post(self.url, data).status_code, 403)
        browse = client.get(reverse("portal:bird-browse"))
        self.assertContains(browse, 'name="csrfmiddlewaretoken"')
        data["csrfmiddlewaretoken"] = str(browse.context["csrf_token"])
        self.assertEqual(client.post(self.url, data).status_code, 200)

    def test_complete_core_collection_preserves_order_and_loads_only_requested_page(self):
        with patch("portal.views.compendium.get_bird_cards", wraps=get_bird_cards) as retrieve:
            response = self.client.post(self.url, {"codes": self.codes, "page": 2})
        expected = self.codes[12:24]
        retrieve.assert_called_once_with(codes=expected)
        self.assertTemplateUsed(response, "portal/compendium/_bird_collection.html")
        self.assertEqual([card.bird.code for card in response.context["cards"]], expected)
        self.assertContains(response, f"Showing 13–24 of {len(self.codes)}")
        self.assertContains(response, 'aria-current="page"', count=2)
        self.assertNotContains(response, "<h1")
        self.assertNotContains(response, 'id="bird-catalog"')

    def test_partial_last_page_and_attribution(self):
        codes = self.codes[:12] + ["red-kite"]
        response = self.client.post(self.url, {"codes": codes, "page": 2})
        self.assertContains(response, "Showing 13–13 of 13")
        profile = reverse("portal:bird-detail", kwargs={"code": "red-kite"})
        self.assertContains(response, f'href="{profile}">Red Kite</a>')
        self.assertContains(response, 'loading="lazy"', count=1)
        self.assertContains(response, "Photography &amp; Attribution")
        self.assertContains(response, 'data-page="1"')
        self.assertNotContains(response, 'data-page="3"')

    def test_profile_name_is_plain_text(self):
        response = self.client.get(reverse("portal:bird-detail", kwargs={"code": "red-kite"}))
        self.assertContains(response, '<h1 class="h4 mb-1">Red Kite</h1>')
        self.assertNotContains(response, 'class="bird-card-name-link"')

    def test_single_card_without_photograph_or_pagination(self):
        BirdCard.objects.filter(code="red-kite").update(macaulay_asset_id="", photographer="")
        response = self.client.post(self.url, {"codes": ["red-kite"], "page": 1})
        self.assertContains(response, "Red Kite")
        self.assertNotContains(response, "Photography &amp; Attribution")
        self.assertNotContains(response, "bird-card-photo")
        self.assertNotContains(response, "data-page=")

    def test_invalid_collections_are_rejected_before_card_loading(self):
        for codes, page in (
            ([], 1),
            (["red-kite", "red-kite"], 1),
            (self.codes + ["red-kite"], 1),
            (self.codes[:12] + ["unknown-bird"], 1),
            (["red-kite"], 0),
            (["red-kite"], 2),
            (["red-kite"], "invalid"),
        ):
            with self.subTest(size=len(codes), page=page):
                with patch("portal.views.compendium.get_bird_cards") as retrieve:
                    response = self.client.post(self.url, {"codes": codes, "page": page})
                self.assertEqual(response.status_code, 400)
                retrieve.assert_not_called()
