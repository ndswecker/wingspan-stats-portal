import re

from django.test import SimpleTestCase
from django.urls import reverse

from portal.services.compendium.rules import render_rulebook


RULEBOOKS = {
    ("core", "standard"): "Core game",
    ("european", "standard"): "European Expansion",
    ("oceania", "standard"): "Oceania Expansion",
    ("asia", "standard"): "Asia · Standard",
    ("asia", "duet"): "Asia · Duet",
    ("asia", "flock"): "Asia · Flock",
    ("americas", "standard"): "Americas · Standard",
    ("americas", "duet"): "Americas · Duet",
    ("americas", "flock"): "Americas · Flock",
}


def rules_url(edition, mode="standard"):
    if mode == "standard":
        return reverse("portal:compendium-rules", kwargs={"edition": edition})
    return reverse("portal:compendium-rules-mode", kwargs={"edition": edition, "mode": mode})


class RulebookTests(SimpleTestCase):
    def test_landing_page_links_to_core(self):
        response = self.client.get(reverse("portal:compendium-home"))
        self.assertContains(response, 'href="/compendium/rules/core/"')

    def test_edition_links_and_selected_rulebook(self):
        for (edition, mode), title in RULEBOOKS.items():
            with self.subTest(edition=edition, mode=mode):
                url = rules_url(edition, mode)
                response = self.client.get(url)
                self.assertContains(response, f"Wingspan · {title}</h1>")
                page = response.content.decode()
                sidebar = page.split("<aside ", 1)[1].split("</aside>", 1)[0]
                label = edition.title()
                if edition in ("asia", "americas"):
                    label += f" · {mode.title()}"
                    self.assertIn(f'id="rules-modes-{edition}" class="collapse rules-children show"', sidebar)
                self.assertIn(f"{label} · Contents", sidebar)
                self.assertIn('id="rules-editions" class="collapse"', sidebar)
                self.assertEqual(
                    re.findall(r'aria-controls="rules-modes-([^"]+)"', sidebar),
                    ["asia", "americas"],
                )
                for slug, choice in RULEBOOKS:
                    link = f'href="{rules_url(slug, choice)}"'
                    self.assertIn(link, sidebar)
                    self.assertContains(response, link, count=1)
                self.assertEqual(sidebar.count('aria-current="page"'), 1)
                self.assertRegex(
                    sidebar,
                    rf'<a href="{re.escape(url)}"\s+class="nav-link[^"]* active"\s+aria-current="page">',
                )

    def test_standard_uses_existing_edition_url(self):
        response = self.client.get("/compendium/rules/asia/standard/")
        self.assertRedirects(response, "/compendium/rules/asia/", fetch_redirect_response=False)

    def test_unsupported_modes(self):
        for edition, mode in [
            ("core", "duet"),
            ("european", "flock"),
            ("oceania", "duet"),
            ("asia", "unknown"),
            ("americas", "unknown"),
        ]:
            with self.subTest(edition=edition, mode=mode):
                response = self.client.get(f"/compendium/rules/{edition}/{mode}/")
                self.assertEqual(response.status_code, 404)
        self.assertIsNone(render_rulebook("asia", "../core"))

    def test_unknown_edition(self):
        self.assertEqual(self.client.get(rules_url("unknown")).status_code, 404)
        self.assertIsNone(render_rulebook("../core"))

    def test_internal_links_target_unique_headings(self):
        for edition, mode in RULEBOOKS:
            with self.subTest(edition=edition, mode=mode):
                html = render_rulebook(edition, mode).html
                headings = re.findall(r'<h[1-6] id="([^"]+)"', html)
                links = re.findall(r'href="#([^"]+)"', html)
                self.assertTrue(links)
                self.assertEqual(len(headings), len(set(headings)))
                self.assertFalse(set(links) - set(headings))

    def test_each_table_has_its_own_responsive_wrapper(self):
        for edition, mode in RULEBOOKS:
            with self.subTest(edition=edition, mode=mode):
                html = render_rulebook(edition, mode).html
                tables = html.count("<table>")
                self.assertGreater(tables, 0)
                self.assertEqual(html.count('class="table-responsive"'), tables)
                self.assertEqual(
                    len(re.findall(r'<div class="table-responsive">\s*<table>', html)),
                    tables,
                )
                self.assertEqual(len(re.findall(r"</table>\s*</div>", html)), tables)

    def test_sidebar_matches_article_headings(self):
        response = self.client.get(rules_url("core"))
        self.assertTemplateUsed(response, "portal/compendium/_rules_sidebar.html")
        page = response.content.decode()
        sidebar = page.split("<aside ", 1)[1].split("</aside>", 1)[0]
        article = page.split('<article class="rulebook">', 1)[1].split("</article>", 1)[0]
        self.assertEqual(
            re.findall(r'href="#([^"]+)"', sidebar),
            re.findall(r'<h[23] id="([^"]+)"', article),
        )
        self.assertIn('aria-controls="rules-group-setup"', sidebar)
        self.assertNotIn('aria-controls="rules-group-sources"', sidebar)

    def test_navigation_groups_subheadings_under_their_section(self):
        sections = render_rulebook("core").sections
        setup = next(section for section in sections if section["id"] == "setup")
        self.assertIn("at-the-table", [child["id"] for child in setup["children"]])

    def test_public_page_renders_rulebook_html(self):
        response = self.client.get(rules_url("core"))

        self.assertTemplateUsed(response, "portal/compendium/rules.html")
        self.assertContains(response, "Wingspan · Core game")
        self.assertContains(response, '<h2 id="setup">Setup</h2>')
        self.assertContains(response, "<table>")
        self.assertContains(response, "<blockquote>")
        self.assertContains(response, "<ol>")
