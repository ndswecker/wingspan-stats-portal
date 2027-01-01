from django.test import SimpleTestCase

from portal.presentation.compendium.power_text import PowerSegment, parse_power_text


class PowerTextTests(SimpleTestCase):
    def test_empty_and_literal_text(self):
        self.assertEqual(parse_power_text(""), ())
        for text in ("Draw a card.", "[bee] or [topaz]", "[unknown] [egg"):
            with self.subTest(text=text):
                self.assertEqual(parse_power_text(text), (PowerSegment(text=text),))

    def test_adjacent_and_repeated_icons_preserve_surrounding_text(self):
        segments = parse_power_text("[card][egg], [emerald] or [card].")
        self.assertEqual(len(segments), 5)
        self.assertEqual(segments[0].icon.label, "Bird card")
        self.assertEqual(segments[1].icon.label, "Egg")
        self.assertEqual(segments[2].text, ", [emerald] or ")
        self.assertEqual(segments[3], segments[0])
        self.assertEqual(segments[4].text, ".")

    def test_inline_asset_paths(self):
        for token, path in {
            "die": "components/die",
            "egg": "components/egg",
            "card": "cards/card",
            "wild": "food/wild",
            "forest": "habitats/forest",
            "star": "nests/star",
            "predator": "powers/predator",
            "flocking": "powers/flocking",
            "bonus_cards": "powers/bonus-cards",
        }.items():
            with self.subTest(token=token):
                segment, = parse_power_text(f"[{token}]")
                self.assertEqual(segment.icon.path, f"portal/images/compendium/icons/{path}.webp")
