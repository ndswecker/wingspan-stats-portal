# Bird Compendium — Rulebook Compendium

## Goal

Give players a public, searchable reference for the game at their table. From [Compendium](epic-overview.md), **Browse Rules** opens the Core game. Visitors can switch rulebooks, jump to a topic, follow a reference to a bird card and share a link to a specific ruling without signing in.

**Each supported combination of edition and game mode has one complete, independently readable Markdown rulebook.** A player should be able to follow setup through final scoring without consulting another edition or filtering out other modes.

## Edition and mode selection

The edition describes which expansion's mechanics the guide covers. The mode determines how players take turns, interact and score. Standard supports 2–5 players, Duet exactly two and Flock six or seven. Two players can choose either Standard or Duet where available.

| Edition | Mode | Canonical URL | Published source |
| --- | --- | --- | --- |
| Core | Standard | `/compendium/rules/core/` | [core.md](../../../data/compendium/rules/core.md) |
| European | Standard | `/compendium/rules/european/` | [european.md](../../../data/compendium/rules/european.md) |
| Oceania | Standard | `/compendium/rules/oceania/` | [oceania.md](../../../data/compendium/rules/oceania.md) |
| Asia | Standard | `/compendium/rules/asia/` | [asia-standard.md](../../../data/compendium/rules/asia-standard.md) |
| Asia | Duet | `/compendium/rules/asia/duet/` | [asia-duet.md](../../../data/compendium/rules/asia-duet.md) |
| Asia | Flock | `/compendium/rules/asia/flock/` | [asia-flock.md](../../../data/compendium/rules/asia-flock.md) |
| Americas | Standard | `/compendium/rules/americas/` | [americas-standard.md](../../../data/compendium/rules/americas-standard.md) |
| Americas | Duet | `/compendium/rules/americas/duet/` | [americas-duet.md](../../../data/compendium/rules/americas-duet.md) |
| Americas | Flock | `/compendium/rules/americas/flock/` | [americas-flock.md](../../../data/compendium/rules/americas-flock.md) |

The sticky sidebar contains a collapsed **Edition** group. Single-mode editions link directly to the book. Asia and Americas expand to show Standard, Duet and Flock. Opening Edition reveals the current group and highlights only the current book. The breadcrumb and mobile Contents button identify the selection.

Selecting a book follows a normal link to its beginning. The URL carries the selection. There is no saved preference or attempt to match the reader's previous topic across books. A URL with a fragment such as `/compendium/rules/asia/duet/#duet-map-placement` opens that specific section.

## Rendering and navigation

1. [URL patterns](../../../app/portal/urls.py) use `portal:compendium-rules` for an edition and `portal:compendium-rules-mode` for a mode. The [compendium_rules view](../../../app/portal/views/compendium.py) defaults to Standard and redirects an explicit `/standard/` suffix to the edition URL for known editions.
2. The [rules service](../../../app/portal/services/compendium/rules.py) checks the edition and mode against `RULE_EDITIONS` before constructing a path. Unsupported combinations return `None`, which the view translates to HTTP 404. A missing registered file is a deployment error.
3. The service reads one UTF-8 file from `data/compendium/rules/` per request. Python-Markdown renders the article and produces the heading tree in one pass using `tables`, `toc` and `sane_lists`. The `ResponsiveTables` tree processor wraps each table in a Bootstrap scroll container.
4. The view passes `rulebook`, `editions`, `edition`, `mode` and `edition_name` to the [page template](../../../app/portal/templates/portal/compendium/rules.html). The article uses `rulebook.html` and the [sidebar](../../../app/portal/templates/portal/compendium/_rules_sidebar.html) iterates over `rulebook.sections`. The same registry drives the edition menu and file selection.

The renderer marks converted HTML safe because the source files are trusted and reviewed in the repository. Markdown permits raw HTML. Keep user-submitted content out of this rendering path. Reading a rulebook requires no rule database, import job or bird lookup. Following a bird link opens the separate [bird profile](bird-card-search.md) workflow.

The [stylesheet](../../../app/portal/static/portal/css/rules.css) keeps desktop navigation independently scrollable. Below Bootstrap's large breakpoint, Contents opens over the article. Bootstrap handles disclosure controls. The [page script](../../../app/portal/static/portal/js/compendium/rules.js) closes the mobile menu on link selection, outside clicks or Escape. Topic titles navigate directly and leading chevrons independently toggle subsections. The article stays expanded for browser Find.

## Editorial conventions

The [published Markdown files](../../../data/compendium/rules/) are the source of truth for the website. Use the [rulebook extracts](../../rules/) and original printings to verify rulings. The earlier [unified ruleset draft](../../rules/consolidated-rules.md) remains an editorial aid for expansion interactions. Its conditional assembly approach was superseded by independent books.

- **Keep the game complete.** Include setup, actions, power timing, round cleanup, goals, bonuses, final scoring, tiebreakers and sources. Record the relevant rulebook revisions and page ranges. Distinguish worked examples and deductions from published rulings.
- **Separate modes.** Write the selected mode's procedure directly. Keep map placement and connected groups in Duet, and the dial, cross-group effects and friendly ties in Flock. Ordinary flocking powers belong wherever those birds are available.
- **Explain optional expansions where they matter.** A newer edition does not imply ownership of every earlier set. For example, Americas explains nectar both with and without Oceania. Give the applicable instructions in the article, including exceptions that change timing or scoring.
- **Prioritize play over inventory.** Keep starting quantities, dice mixes, equipment requirements and goal counts used in play. Omit box totals. Explain which decks to combine without implying that all expansions are required.
- **Review shared corrections across books.** Duplication keeps each document portable and the renderer simple. When correcting a shared rule, check all affected editions and modes. Preserve differences that follow from their actual rules.

### Headings, links and tables

Use one `#` title, `##` for major topics and `###` for sidebar children. Deeper headings remain in the article. Keep headings unique and stable. Renaming one can change its generated ID and break shared bookmarks even when local references are updated.

Use ordinary Markdown links such as `[food costs](#food-costs)`. Use numbered lists for procedures, blockquotes for worked examples and ordinary Markdown tables for comparisons. The renderer supplies responsive wrappers and the stylesheet handles wrapping and row shading. Editors need no HTML or manual sidebar entries.

### Bird card references

Link the first meaningful mention of each bird in a paragraph, example, list item or table row. Repeat links where readers may arrive independently. Leave repeated mentions in the same passage as plain text.

```markdown
> **Example.** A [Red Kite] replaces a bird with two tucked cards.
> The replaced bird becomes a third card under the Red Kite.

<!-- Bird card references -->

[Red Kite]: /compendium/birds/red-kite/
```

Place definitions alphabetically after Sources, once per bird per document. Use the exact permanent `code` from the [bird datasets](../../../data/compendium/birds/) and the public bird-detail path. Use an explicit label such as `[Anna’s][Anna’s Hummingbird]` for shortened names. Leave miniature hummingbirds unlinked until they have suitable profiles.

Links are authored explicitly. Runtime name matching would introduce ambiguity and unnecessary lookups. If the profile URL changes, review the reference definitions across all books.

## Adding an edition or mode

1. Establish the supported modes and source revisions. Create each complete book and review its procedures and examples for the intended player count.
2. Register the slug and modes in `RULE_EDITIONS` in display order. A single-mode edition uses `<edition>.md`. A multi-mode edition uses `<edition>-<mode>.md` for every mode, including Standard. When adding a second mode, rename the existing Standard file in the same change. Keep its public URL stable.
3. Update the table above and the [rulebook tests](../../../app/portal/tests/test_compendium_rules.py), including title expectations, mode groups and invalid combinations. Check the display label generated from the slug. The current view assumes every edition supports Standard.
4. Include every registered Markdown file in the deployment. The local reference PDFs are unnecessary for serving the pages.

## Verification checklist

- Run the Django rulebook tests for routing, selection, rendered headings, internal links and responsive table wrappers.
- Separately check bird references for unresolved labels and invalid codes against the JSON datasets. Verify representative links against imported bird profiles. Internal heading checks alone cannot detect a missing bird profile.
- Open each book at desktop and mobile widths. Check the selected item with both mode groups expanded, keyboard access, direct fragment URLs, sticky header clearance and horizontal scrolling within wide tables.
- Follow a bird link and use browser Back. Check that switching books starts at the new document, and that a reader can complete a round and calculate a score using only that mode's instructions.
