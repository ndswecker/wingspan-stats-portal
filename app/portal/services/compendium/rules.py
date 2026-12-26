"""Render the repository's Compendium rulebooks."""

from dataclasses import dataclass
from xml.etree.ElementTree import Element

import markdown
from django.conf import settings
from django.utils.safestring import SafeString, mark_safe
from markdown.treeprocessors import Treeprocessor

RULE_EDITIONS = {
    "core": ("standard",),
    "european": ("standard",),
    "oceania": ("standard",),
    "asia": ("standard", "duet", "flock"),
    "americas": ("standard", "duet", "flock"),
}


@dataclass
class RenderedRulebook:
    html: SafeString
    sections: list[dict]


class ResponsiveTables(Treeprocessor):
    """Give each Markdown table its own Bootstrap scroll container."""

    def run(self, root):
        # Collect parents before inserting wrappers so we never revisit a table.
        for parent in root.findall(".//table/.."):
            for index, child in enumerate(parent):
                if child.tag == "table":
                    wrapper = Element("div", {"class": "table-responsive"})
                    wrapper.append(child)
                    parent[index] = wrapper


def render_rulebook(edition: str, mode: str = "standard") -> RenderedRulebook | None:
    """Render a supported edition and mode with its own heading navigation."""
    modes = RULE_EDITIONS.get(edition, ())
    if mode not in modes:
        return None

    filename = f"{edition}-{mode}.md" if len(modes) > 1 else f"{edition}.md"
    source = settings.BASE_DIR.parent / "data" / "compendium" / "rules" / filename
    renderer = markdown.Markdown(
        extensions=["tables", "toc", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "2-3"}},
    )
    renderer.treeprocessors.register(ResponsiveTables(renderer), "responsive_tables", 15)
    html = renderer.convert(source.read_text(encoding="utf-8"))
    # Markdown allows raw HTML. Only render the repository-owned editions above.
    return RenderedRulebook(html=mark_safe(html), sections=renderer.toc_tokens)
