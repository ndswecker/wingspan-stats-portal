# Bird Compendium — Browse Birds by Attribute

*Design agreed for hybrid browsing. Implementation is divided into six reviewable stages.*

## Goal

Let anyone explore the [Bird Compendium](epic-overview.md) by combining card attributes, even if they do not know a bird's name. A visitor should be able to answer “Which birds have pink powers?” and then “Which of those are in Core?” without starting over.

## Decision and rationale

Visitors see every matching bird in a compact text grid. Django supplies the searchable catalog once per page load. JavaScript filters it locally and updates the grid immediately. Only **View Bird Card Details** requests fully presented cards from Django, with further requests as the visitor pages through them.

The catalog grows slowly and visitors may try many combinations in one visit. The lightweight grid keeps all options visible without repeated database queries or photograph downloads. On demand, Django can reuse the existing profile presentation logic and limit the work to one page of detailed cards. The tradeoffs are a larger initial response, a dependency on JavaScript, and the need to keep asynchronous detail requests consistent with the current filters.

Across 707 unique cards in 11 [bird source files](../../../data/compendium/birds/), the 19 fields below measured **420.1 KB as JSON** and **46.5 KB with gzip level 6**. Omitting power text reduced the compressed size to 32.8 KB. Including it enables local phrase searches for about 14 KB extra compressed. Keep descriptive field names for readability.

These measurements use standard JSON serialization with source-file values and sparse payment options. They exclude shared labels, HTML, scripts, styles, and images. Verify actual response compression, transfer size, and browser responsiveness during implementation.

## Initial catalog and JSON contract

Send one record per permanent bird code. Load all 19 fields from the first implementation stage so later filters can use the same data.

| Purpose | Fields |
|---|---|
| Profile link and name search | `code`, `common_name`, `scientific_name` |
| Edition | `card_set` |
| Powers | `power_color`, `power_categories`, `power_text` |
| Designations | `is_predator`, `is_flocking`, `has_bonus_card_power` |
| Placement and payment | `habitats`, `food_cost`, `payable_costs` |
| Nesting and scoring | `nest_type`, `egg_capacity`, `victory_points` |
| Physical attributes | `wingspan_cm`, `beak_left`, `beak_right` |

Supply shared labels and activation timing once per page. Keep habitats and categories as lists. Preserve each payment alternative as a separate object, omitting zero quantities and retaining an empty object for a free option. Preserve nulls for wildcard wingspan and no nest. Exclude flavor text, external references, photo credits, and images from the initial dataset.

Use a JSON array of records with consistent keys. Use strings for names, text and reference codes, booleans for flags and directions, and integers for quantities and measurements. Use an empty string for blank powers and an empty list for unassigned categories. Use the same identifiers in records and shared reference labels. Where a model stores only a reference name, map it to the corresponding catalog code during serialization.

Example from the [European catalog](../../../data/compendium/birds/european.json) with only the 19 browsing fields retained.

```json
{
  "code": "red-kite",
  "common_name": "Red Kite",
  "scientific_name": "Milvus milvus",
  "card_set": "european",
  "power_color": "white",
  "power_text": "Instead of paying any costs, you may play this bird on top of another bird on your player mat. Discard any eggs and food from that bird. It becomes a tucked card.",
  "is_predator": true,
  "is_flocking": false,
  "has_bonus_card_power": false,
  "nest_type": "platform",
  "egg_capacity": 2,
  "victory_points": 4,
  "wingspan_cm": 157,
  "beak_left": true,
  "beak_right": false,
  "food_cost": 2,
  "habitats": [
    "forest",
    "grassland",
    "wetland"
  ],
  "power_categories": [
    "tucking",
    "alternative_payment"
  ],
  "payable_costs": [
    {
      "rodent": 1,
      "wild": 1
    },
    {
      "card_on_board": 1
    }
  ]
}
```

## Visitor experience

### Browse and narrow the collection

Open **Browse Birds** alongside [Find a Bird](bird-card-search.md) on the Compendium landing page. Start with **Filters** and **Matching Birds** expanded. Each section collapses independently. Keep the match count, active filters, reset action, and **View Bird Card Details** accessible outside the scrolling grid.

Show every match in common-name order, breaking ties by permanent code. Use a dense, responsive grid without pagination or individual selection. Start with a bounded, scrollable region on desktop so hundreds of matches do not push the action out of reach.

Keep filter selections in JavaScript memory only. Collapsing a section or paging through details preserves selections on the current page. Filtering leaves the URL unchanged and creates no browser history entries. Opening or refreshing Browse Birds always starts with the unrestricted catalog.

Recompute from the complete catalog on each valid change. Selecting Pink narrows the current source snapshot from 707 birds to 51. Adding Base Game (Core) leaves 12, including the American Avocet. Removing Base Game restores 51. Clearing all filters restores 707. Preserve filters when no birds match and provide a clear way to reset.

### Compact mini-cards

Use five fields from the initial catalog. No extra bird data or image requests are needed.

| Field | Presentation |
|---|---|
| `common_name` | Center the semibold name on the first line. Reserve space for the ribbon and allow long names to wrap. |
| `victory_points` | Show the value in bold with the VP label on the second line, including zero. |
| `wingspan_cm` | Show the printed wingspan beside the points, such as **102 cm**. Display a wildcard as `*` without units. |
| `power_color` | Tint the entire background using the corresponding brown, pink, white, teal, or yellow power palette. Maintain strong text contrast. |
| `card_set` | Identify the edition with the shared corner ribbon described below. |

Keep the default text to the name, points, and wingspan. Expose the full edition and power color to screen readers and in a tooltip available on hover and keyboard focus. Make the same information accessible on touch devices.

Start with a responsive width of 140–160 px, a typical two-line height of 40–46 px, 3–4 px padding, and a 3 px grid gap. Use no shadow. Treat these as density targets and allow cards to grow for long names and text zoom.

### Reusable edition ribbons

Create a shared Compendium CSS component for a diagonal ribbon in the upper-left corner. Map each [card set](../../../data/compendium/reference/card_sets.json) to one consistent treatment. Leave Base Game (Core) unmarked, with no separate Swift Start treatment. Give each expansion and promotional pack a distinct color and short identifier so similar hues remain distinguishable. Keep the ribbon independent of the power tint.

Use a configurable size with a starting footprint of 22–26 px on mini-cards. Implement ribbons on mini-cards in Stage 1. Reuse the same component and edition mapping on standard bird cards in a later, separate change.

### View Bird Card Details

The action applies to the entire matching collection. Set the collection limit to the size of the Core edition (180 unique birds in the current [Core file](../../../data/compendium/birds/core.json)). Any combination of editions qualifies within that limit.

| Matching birds today | Action |
|---|---|
| 0 | Disable the button and show the empty state. |
| 1–180 | Enable the button, including for the complete Base Game. |
| 181 or more | Disable the button and explain how far to narrow the results. Keep every mini-card available. |

On success, collapse both sections and show a full-card grid below them on the same page. Keep a summary of the active filters visible. Start with **12 full cards per page** and show the current range and collection total. The full Core edition spans 15 pages. Paging replaces only the detail region. Preserve filter values and allow visitors to reopen either section without losing results.

Changing criteria or resetting clears previous details, resets detail pagination, and reopens Matching Birds. Require a fresh button click to load the new collection. Ignore late responses for superseded searches or pages. On failure, preserve the current selections and provide a retry action. Show loading and error feedback in the detail region.

Support keyboard navigation, readable labels, and narrow screens. If JavaScript is unavailable, explain the limitation and link to the Compendium home.

## Filter layout

Place a single text search above the full-width, collapsible Filters panel. On desktop, arrange the five groups above Matching Birds as follows. On narrow screens stack the groups and allow each to collapse independently. Collapsing a group preserves its selections.

| Position | Group | Controls |
|---|---|---|
| Top, full width | Editions | Ribbon buttons in two rows, one for Base Game and expansions, one for promotional packs |
| Middle, left | Powers | Tinted power colors with activation timing, designation controls and an expandable category checklist with selected count |
| Middle, center | Habitat & Nesting | Habitat and nest icons with labels, egg capacity range |
| Middle, right | Food | Resource cost range, food icons and alternative payments from hand or board |
| Bottom, full width | Bird Characteristics | Victory point range, wingspan range and wildcard options, beak direction |

Use the same ribbon styles and power tints as the mini-cards. Mark selections with a check and outline in addition to color. Keep removable active-filter labels, the live match count, **Reset All Filters** and the detail action visible when Filters is collapsed. Allow clearing a single attribute or group. Reset all restores unrestricted ranges, default modes and the full catalog.

## Matching and feedback

Start unrestricted. Apply every active attribute together (**AND**). Within editions, power colors or printed nest types, match any selected value (**OR**). Clicking a selected option removes it. Clearing the last choice removes that restriction. Pink plus Base Game and European therefore returns 17 pink birds in the source snapshot.

| Filter | Behavior |
|---|---|
| Editions | Select individual sets. Bulk controls select all expansions or all promotional packs in their respective rows. Base Game is separate from the expansions. |
| Power colors | Select one or more colors. Show the timing alongside each label. |
| Power designations | For Predator, Flocking and Bonus Card independently, offer explicit Any, Include and Exclude states using the stored flags. |
| Power categories | Offer the catalog categories (currently 15) with Any/All matching and a separate option for no assigned categories. |
| Habitat | Offer Forest, Grassland and Wetland with Any/All matching. |
| Nest type | Match printed types. Star and No nest are distinct choices. |
| Beak direction | Choose Any, Left, Right, Both or Neither. Left and Right each include birds facing both ways. |
| Food | Combine the resource range and Any/All ingredient choices within one payment option as described below. |
| Text | After a short typing pause, match a partial common name, scientific name, permanent code or power phrase, case-insensitively. Preserve Find a Bird’s accent handling for common names. Offer a separate blank-power filter. |

For multi-valued attributes default to **Any**. With more than one choice, **All** requires every selected value and permits additional values. A three-habitat bird qualifies for Forest and Wetland together. Always count a bird once.

### Contextual counts

Show a count beside each categorical option. Apply all other attributes and evaluate that option on its own, ignoring the current selection for its attribute. For example, with Pink and Base Game selected, European still shows 5. Adding it brings the total from 12 to 17. For Pink and Base Game, Forest shows 4, Grassland 7 and Wetland 6. These counts overlap. They describe membership, not the predicted total after a click.

Recompute from the full catalog on valid changes. Create mini-cards once and toggle their visibility. Keep keyboard focus on the control being adjusted. Preserve valid selections and report invalid choices, conflicting modes or bounds inline. Keep the last valid results while an entry is incomplete.

## Shared range control

Use one reusable template, CSS treatment and JavaScript controller. The left stepper edits the minimum and the right edits the maximum. Between them, highlight the included interval on a horizontal track with two draggable handles. Show units and a short description such as **At least 5 VP**, **30–65 cm** or **Exactly 2 eggs**.

| Attribute | Current bounds | Source |
|---|---|---|
| Egg capacity | 0–6 eggs | `egg_capacity` |
| Victory points | 0–9 VP | `victory_points` |
| Wingspan | 8–303 cm | Numeric `wingspan_cm` values |
| Resource cost | 0–3 resources | Totals of individual payment options |

Derive bounds once from the complete catalog. Start each endpoint at its outer limit and keep the scale fixed as other filters change. Use inclusive integer bounds with a step of one.

- Provide up and down buttons on each side. Click for one step or hold to repeat with acceleration. Support direct numeric entry and keyboard adjustments.
- Drag either handle with mouse or touch. Keep handles, fields, descriptions and results synchronized through a single pair of values.
- Prevent crossing. Disable steps beyond the outer bounds or past the opposite endpoint. Reject invalid typed values with a field-level message.
- Equal endpoints perform an **exact search**, including zero where available. Show one marker while keeping both endpoints operable so visitors can reopen the interval in either direction.
- Reset restores the full interval. The component reports values to the matching logic and has no knowledge of bird attributes.

### Wildcard wingspans

An unrestricted wingspan includes numeric values and printed wildcards. Restricting either bound excludes wildcards unless **Include wildcards** is selected. **Wildcards only** temporarily disables the numeric controls and matches only null wingspans (12 in the current catalog). Restore the previous interval when leaving this mode. Clearing wingspan resets both options.

## Resource cost and payment ingredients

Keep `food_cost` as the inherent printed cost for statistics per the [database design](database-design.md). Label the range **Resource Cost** and explain that each food token, card from hand or bird replaced on the board counts as one resource.

On initial load, JavaScript sums the quantities in each `payable_costs` object once. Keep each derived total paired with its ingredients in memory. No extra JSON field is required. A bird matches if **one complete payment option satisfies both the inclusive range and the ingredient filter**.

Offer invertebrate, seed, fruit, fish, rodent, nectar, wild, card from hand and bird on board. Match positive quantities only. Wild matches an explicit wild ingredient. Offer Free for a zero-total option (`{}`). For example, separate seed-only and fish-only options cannot satisfy All with seed and fish.

| Bird | Complete payment options | Matching exact costs |
|---|---|---|
| Eastern Imperial Eagle | Three rodents, or replace any number of them one-for-one with cards from hand | 3 only |
| Red Kite | One rodent plus one wild food, or one bird on the board | 1 or 2 |

Red Kite matches exactly 1 with Bird on board and exactly 2 with Rodent. It fails exactly 1 with Rodent and exactly 2 with Bird on board. Count it once when both alternatives qualify.

## Fit with the application

- Add a public browse route at `/compendium/birds/` and a same-page detail request endpoint in `portal/urls.py`. Keep HTTP handling in `portal/views/compendium.py`. Preserve existing search and profile routes.
- Use a dedicated service function such as `get_bird_filter_options()` to prepare the ordered catalog in `portal/services/compendium/` from the [bird models](../../../app/portal/models/compendium/birds.py). Avoid per-bird queries. Embed data with Django’s `json_script` and derive the collection limit in JavaScript by counting Core birds once at initialization.
- Keep matching separate from rendering in `portal/static/portal/js/compendium/`. Starting in Stage 3, use the Fetch API to submit the ordered matching codes and requested page. Keep the full collection in the browser between requests. Django validates and retrieves the submitted codes without reimplementing filter predicates.
- Validate the collection and page in a Django form in `portal/forms/compendium.py`. Enforce the Core limit independently on the server. Reject empty, oversized, duplicate, or unknown codes and invalid pages. Validate membership with a lightweight code query. Slice the validated codes before calling [get_bird_cards()](../../../app/portal/services/compendium/bird_lookup.py) so only one page receives full relationship loading and presentation.
- Return a Django-rendered HTML fragment with the grid and pagination. Reuse the presentation builder and adapt the [bird card template](../../../app/portal/templates/portal/compendium/_bird_card.html) for multiple cards, including appropriate headings and [photograph credits and failure handling](bird-card-photographs.md) for dynamically inserted images. Confirm gallery display permissions before publication.

No schema changes or new dependencies are anticipated.

## Implementation stages and acceptance checks

1. **Browsing foundation.** Deliver the 19-field catalog, landing-page link, compact grid, shared CSS ribbon component, and independently collapsible sections. Verify one mini-card per bird, all five power tints, unmarked Core cards, distinct expansion and promo ribbons, zero points, and wildcard wingspans. Check that ribbons clear long names at increased zoom, edition and power labels are accessible, and no photos load initially.
2. **Interactive filtering.** Build the responsive panel, edition and color toggles, contextual counts, removable labels, reset and collection eligibility. Follow the Stage 2 plan below.
3. **Detailed collection.** Connect View Bird Card Details to validated, paginated Django fragments. Verify same-page transitions, ordering, a partial last page, the complete Core collection, rejected requests, retries, stale responses, and clearing details after filter changes.
4. **Categorical filters.** Add habitat, nest type, beak direction, power categories and designations. Check Any/All, inclusion and exclusion, overlapping counts, both-facing birds, and Star versus No nest.
5. **Reusable numeric ranges.** Add egg capacity, victory points and wingspan. Check exact values including zero, coincident handles, blocked crossing, held buttons, direct entry, keyboard and touch dragging, wildcard modes and resets.
6. **Payments and text.** Reuse the range for resource cost. Check the Eagle and Kite examples, free and wild payments, Any/All ingredients, accented names, blank powers and text combined with other criteria.

Use Django tests for serialization, validation, views, and page-sized retrieval. Check browser matching with controlled fixtures. Verify keyboard and mobile use, refresh behavior and existing Find a Bird behavior. Treat catalog counts as snapshot checks.

## Stage 2 implementation plan

Activate the existing Filters section with editions and power colors only. Use the Stage 1 catalog and mini-card elements. No backend changes or additional requests are needed. Calculate whether the matching collection contains at least one bird and at most the Core count. Stage 3 adds the **View Bird Card Details** button and retrieval.

Use labeled toggle buttons with `aria-pressed`. Bulk selections preserve choices outside their subgroup. Keep zero-count choices visible and selectable. Show a clear empty-result message while retaining the controls. Announce the live total politely and keep the active labels and reset action available when the panel is collapsed.

### Planned files under `app/portal/`

| File | Change |
|---|---|
| `templates/portal/compendium/_bird_filters.html` | Create the edition and power color controls with bulk and group actions. |
| `static/portal/js/compendium/bird_filters.js` | Create a module for in-memory selections, matching, contextual counts and collection eligibility independent of the DOM. |
| `templates/portal/compendium/bird_browse.html` | Reveal the filter panel, include the controls and add the summary and empty state. |
| `static/portal/js/compendium/bird_browse.js` | Connect controls to the filtering module and update the existing grid, counts and removable labels. |
| `static/portal/css/bird_browse.css` | Style responsive controls and selection states using shared power tints and existing edition ribbons. |
| `tests/test_bird_browse.py` | Extend template and catalog metadata coverage. |

### Stage 2 browser checks

- Select Pink (51), add Base Game (12), then add European (17). Check that European shows 5 before selection. Remove individual labels and clear each group independently.
- Select Base Game and Teal for zero matches. Clear Teal to recover 180 eligible birds. European plus four promo packs gives 181, above the limit.
- Check that bulk selection preserves Base Game, keyboard navigation skips hidden cards and collapsing either section preserves selections.
- Verify that filter changes leave the address bar unchanged and issue no requests. Both **Reset All Filters** and a page refresh should show all 707 birds with no active filters.

## Scope exclusions

Individual mini-card selection, separate hummingbird cards, saved searches, comparisons, and aggregate statistics are outside this workflow.
