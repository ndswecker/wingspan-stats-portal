import re

from django.test import SimpleTestCase
from django.urls import reverse

from portal.services.compendium.rules import RULE_EDITIONS, render_rulebook


def rules_url(edition):
    return reverse("portal:compendium-rules", kwargs={"edition": edition})


class RulebookTests(SimpleTestCase):
    def test_landing_page_links_to_core(self):
        response = self.client.get(reverse("portal:compendium-home"))
        self.assertContains(response, 'href="/compendium/rules/core/"')

    def test_edition_links_and_selected_rulebook(self):
        titles = {
            "core": "Core game",
            "european": "European Expansion",
            "oceania": "Oceania Expansion",
            "asia": "Asia",
            "americas": "Americas",
        }
        for edition, title in titles.items():
            with self.subTest(edition=edition):
                response = self.client.get(rules_url(edition))
                self.assertContains(response, f"Wingspan · {title}</h1>")
                sidebar = response.content.decode().split("<aside ", 1)[1].split("</aside>", 1)[0]
                self.assertIn(f"{RULE_EDITIONS[edition]} · Contents", sidebar)
                self.assertIn('aria-controls="rules-editions"', sidebar)
                self.assertIn('id="rules-editions" class="collapse"', sidebar)
                for slug in titles:
                    link = f'href="{rules_url(slug)}"'
                    self.assertIn(link, sidebar)
                    self.assertContains(response, link, count=1)
                self.assertContains(
                    response,
                    f'<a href="{rules_url(edition)}" class="nav-link active" '
                    f'aria-current="page">{RULE_EDITIONS[edition]}</a>',
                    html=True,
                )

    def test_unknown_edition(self):
        self.assertEqual(self.client.get(rules_url("unknown")).status_code, 404)
        self.assertIsNone(render_rulebook("../core"))

    def test_internal_links_target_unique_headings(self):
        for edition in RULE_EDITIONS:
            with self.subTest(edition=edition):
                html = render_rulebook(edition).html
                headings = re.findall(r'<h[1-6] id="([^"]+)"', html)
                links = re.findall(r'href="#([^"]+)"', html)
                self.assertTrue(links)
                self.assertEqual(len(headings), len(set(headings)))
                self.assertFalse(set(links) - set(headings))

    def test_each_table_has_its_own_responsive_wrapper(self):
        for edition in RULE_EDITIONS:
            with self.subTest(edition=edition):
                html = render_rulebook(edition).html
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
