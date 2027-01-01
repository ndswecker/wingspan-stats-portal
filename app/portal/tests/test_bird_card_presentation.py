from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from portal.models import BirdCard
from portal.services.compendium.bird_importer import import_birds
from portal.services.compendium.compendium_loader import load_compendium
from portal.services.compendium.reference_importer import import_references


class BirdCardPresentationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        dataset = load_compendium(settings.BASE_DIR.parent / "data" / "compendium")
        eagle = next(card for card in dataset.bird_cards if card["code"] == "bald-eagle")
        import_birds([eagle], import_references(dataset.references))

    def test_photograph_and_species_link_are_independent(self):
        url = reverse("portal:bird-detail", kwargs={"code": "bald-eagle"})
        for photo, profile in ((True, True), (True, False), (False, True), (False, False)):
            with self.subTest(photo=photo, profile=profile):
                BirdCard.objects.filter(code="bald-eagle").update(
                    ebird_species_code="baleag" if profile else "",
                    macaulay_asset_id="516458921" if photo else "",
                    photographer="Maxime Légaré-Vézina" if photo else "",
                )
                response = self.client.get(url)
                self.assertContains(response, "Bird Attributes")
                if photo:
                    self.assertContains(
                        response,
                        'src="https://cdn.download.ams.birds.cornell.edu/api/v2/asset/516458921/480"',
                    )
                    self.assertContains(response, 'alt="Bald Eagle"')
                    self.assertContains(response, "Bald Eagle © Maxime Légaré-Vézina")
                    self.assertContains(response, "Cornell Lab of Ornithology |")
                    self.assertContains(response, "Photography &amp; Attribution")
                    self.assertContains(response, "Photographers retain copyright")
                    self.assertContains(response, 'href="https://www.macaulaylibrary.org/"')
                    self.assertContains(
                        response, 'href="https://macaulaylibrary.org/asset/516458921"', count=2,
                    )
                else:
                    self.assertNotContains(response, "bird-card-photo")
                    self.assertNotContains(response, "macaulaylibrary.org")
                    self.assertNotContains(response, "Photography &amp; Attribution")
                    self.assertNotContains(response, "Maxime Légaré-Vézina")
                if profile:
                    self.assertContains(response, 'href="https://ebird.org/species/baleag"')
                else:
                    self.assertNotContains(response, "View on eBird")

    def test_power_designations_are_independent_of_inline_icons(self):
        text = "After [predator], draw 1 [card]. <example> [bee]"
        BirdCard.objects.filter(code="bald-eagle").update(
            power_text=text, is_predator=False, is_flocking=True, has_bonus_card_power=True,
        )
        response = self.client.get(reverse("portal:bird-detail", kwargs={"code": "bald-eagle"}))
        card = response.context["card"]
        self.assertEqual(card.bird.power_text, text)
        self.assertEqual([icon.label for icon in card.power_icons], ["Flocking", "Bonus Card"])
        self.assertContains(response, 'alt="Flocking"')
        self.assertContains(response, 'alt="Bonus Card"')
        self.assertContains(response, 'alt="Predator"', count=1)
        self.assertContains(response, "After <img")
        self.assertContains(response, ">, draw 1 <img")
        self.assertContains(response, ">. &lt;example&gt; [bee]")
