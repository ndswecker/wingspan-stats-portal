# Bird Compendium — Browse Birds by Attribute

*Browse Birds supports detailed collections, numeric ranges, editions, power colors, habitats, food, beak directions and nest types. Power categories, designations and text search remain planned.*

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

The embedded catalog contains an ordered `birds` array and shared `editions` and `power_colors` dictionaries keyed by code. Use strings for names, text and reference codes, booleans for flags and directions, and integers for quantities and measurements. Use an empty string for blank powers and an empty list for unassigned categories. Use the same identifiers in records and shared reference labels. Where a model stores only a reference name, map it to the corresponding catalog code during serialization.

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

Display the same live total in the accordion heading, for example **Filters (97 of 707 birds)**, and in the summary below the controls. Keep the heading count visible when Filters is collapsed. Update both from the same matches on initial load, every selection change and reset. Only the summary announces changes through a polite live region.

Show every match in common-name order, breaking ties by permanent code. Use a dense, responsive grid without pagination or individual selection. Start with a bounded, scrollable region on desktop so hundreds of matches do not push the action out of reach.

Keep filter selections in JavaScript memory only. Collapsing a section or paging through details preserves selections on the current page. Filtering leaves the URL unchanged and creates no browser history entries. Opening or refreshing Browse Birds always starts with the unrestricted catalog.

Recompute from the complete catalog on each valid change. Selecting Pink narrows the current source snapshot from 707 birds to 51. Adding Base Game (Core) leaves 12, including the American Avocet. Removing Base Game restores 51. Clearing all filters restores 707. Preserve filters when no birds match and provide a clear way to reset.

### Compact mini-cards

Display five fields and use the permanent `code` for a full-card link to the dedicated profile. Left and right arrows move between visible cards, Enter follows the link and Escape returns focus to the grid. Mini-cards require no photograph requests.

| Field | Presentation |
|---|---|
| `common_name` | Center the semibold name on the first line. Reserve space for the ribbon and allow long names to wrap. |
| `victory_points` | Show the value in bold with the VP label on the second line, including zero. |
| `wingspan_cm` | Show the printed wingspan beside the points, such as **102 cm**. Display a wildcard as `*` without units. |
| `power_color` | Tint the entire background using the corresponding brown, pink, white, teal, or yellow power palette. Maintain strong text contrast. |
| `card_set` | Identify the edition with the shared corner ribbon described below. |

Keep the default text to the name, points, and wingspan. Expose the full edition and power color to screen readers and in a tooltip available on hover and keyboard focus. The **Show edition and power labels** checkbox reveals both labels across the grid, including on touch devices.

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

Each full card in the collection links its common name to the dedicated profile. The profile itself uses a plain heading. Lazy-load photographs with credits and preserve the source link if an image fails. Show pagination above and below multi-page results.

Changing criteria or resetting clears previous details, resets detail pagination, and reopens Matching Birds. Require a fresh button click to load the new collection. Ignore late responses for superseded searches or pages. On failure, preserve the current selections and provide a retry action. Show loading and error feedback in the detail region.

Support keyboard navigation, readable labels, and narrow screens. If JavaScript is unavailable, explain the limitation and link to the Compendium home.

## Filter layout and matching

All active groups must match (**AND**). An empty group imposes no restriction. Recompute from the full catalog, toggle the existing mini-cards and count each qualifying bird once. Keep zero-count options selectable. Preserve keyboard focus and announce the updated total politely.

| Order | Controls | Behavior |
|---|---|---|
| Editions | Five Base Game and expansion buttons, then six promo buttons. Use compact labels, edition ribbons and full accessible names. | Match any selected edition (**OR**). All expansions excludes Base Game. Each bulk action preserves selections outside its subgroup. |
| Power color | Five tinted buttons with color names and counts. Expose activation timing in tooltips and accessible text. | Match any selected color (**OR**). Pink with Base Game and European returns 17 birds. |
| Habitat and food | Three habitat icons beside eight food dice. | Require all selected attributes in each group, with optional exact matching. |
| Beak direction | Right, Left and Neither. | Each direction includes birds facing both ways unless Only is active. Selecting both requires both directions. Neither is exclusive. |
| Nest type | Six independent toggles. | Match any selected printed type (**OR**), including explicit choices for Wild and No Nest. |
| Numeric ranges | Victory points, egg capacity, resource cost and wingspan. | Apply each inclusive interval independently. |

Toggle individual editions and colors off by selecting them again. Retain **All expansions** and **All promo packs**. Omit group Clear buttons. Keep the count, removable labels, **Reset All Filters** and **View Bird Card Details** outside the collapsible panels. Reset all reopens Filters, clears selections and exact modes, resets ranges and wildcard choices, and restores the full catalog.

### Responsive layout

- Below 54rem of available filter panel width, stack editions and promo packs, power colors, the icon grid, **Filter help** and the numeric ranges in that order.
- At 54rem or wider, split the upper area into 60% and 40% columns with a subtle vertical divider. Keep editions, promos and colors on the left. Place the icon grid and help on the right. Adapt abbreviated edition labels to the width of their own column.
- Keep the ranges below both columns. At viewport widths below 48rem use one column, from 48rem to below 75rem use two, and from 75rem use four. Top-align each range at its natural height so the wingspan presets do not stretch shorter controls.
- Keep **Filter help** collapsed initially. Use a native disclosure beneath the nests to explain icon selection and exact matching. Associate the relevant guidance with each icon group for assistive technology.

### Icon grid

Center the grid within a maximum width of 23rem. Keep these three rows together on desktop and mobile. Vertical dividers separate the habitat and beak columns from the food dice. Row alignment has no effect on matching.

| Habitat | Food | Food | Food | Beak |
|---|---|---|---|---|
| Forest | Invertebrate | Seed | Fruit | Right |
| Grassland | Fish | Rodent | Nectar | Left |
| Wetland | Wild | No Food | Empty | Neither |

Place all six nests in a separate, equally spaced row spanning the grid, with horizontal dividers above and below. Keep the row intact on mobile.

Use existing artwork with accessible group names and icon labels. Omit visible group headings and the Any/All switch. Style the food dice with CSS wood grain, bevels, shadows and lift and press feedback. Respect reduced motion. Use teal highlights and checkmarks for included icons and an amber ONLY badge for exact selections.

### Beak direction

Use the existing `beak_right` and `beak_left` flags. With no selection, accept all birds. A single directional button cycles through Include, Only and unselected on successive activations.

| Selection | Required flags |
|---|---|
| Right | Right is true, regardless of Left |
| Right ONLY | Right is true and Left is false |
| Left | Left is true, regardless of Right |
| Left ONLY | Left is true and Right is false |
| Right and Left | Both are true |
| Neither | Both are false |

Selecting the opposite direction, even from Only, requires both flags. Selecting either active direction in that pair removes it immediately and leaves the other in Include. Neither clears both directions and any exact mode. Selecting Neither again clears it. Selecting a direction replaces Neither. Neither and the pair have no additional Only step.

### Nest types

Order the buttons **Bowl, Cavity, Ground, Platform, Wild, No Nest**. Each toggles on and off. A bird has one printed nest type, so adding a type broadens the selection. Clearing the last type removes the restriction.

Wild matches only `nest_type = "star"`. For example, select Bowl and Wild to include both. No Nest matches only a null `nest_type`, independently of egg capacity. Reuse the slashed-circle No Food artwork without the wooden die and label it **No nest**. The two controls operate independently.

### Habitat and food three-state buttons and exact sets

Each group has an independent selection and exact-match flag. Each activation counts separately, with no double-click timing requirement. Support click, tap and keyboard activation.

| Action | Result for that group | Indicator |
|---|---|---|
| Activate an unselected icon | Add it and enter **Include**. The bird must have every selected attribute. Extras are allowed. | Teal highlights and checks |
| Activate any selected icon in Include | Enter **Only** for the entire selected set. The bird must have exactly those attributes. | Amber highlight and ONLY badge on every selected icon |
| Activate any selected icon in Only | Remove that icon. Remaining selections return to Include. Removing the last icon restores Neutral. | Removed icon returns to its resting appearance |

Adding a new icon during Only also returns that group to Include. Removing a summary label removes its icon immediately and clears exact mode for that group. Other groups retain their state. Show ONLY in the active labels. Use `aria-pressed` for selection and describe the current state, count and next action in accessible labels and tooltips.

For example, selecting Forest and Wetland includes birds eligible for all three habitats. Activating Forest again requires exactly Forest and Wetland. Activating Forest once more leaves Wetland in Include mode. Forest ONLY corresponds to the Forester bonus.

### Contextual counts

- Edition, power color and nest controls report membership under all other restrictions, ignoring their own group. With Pink and Base Game selected, European shows 5. Adding it changes the total from 12 to 17.
- Selected habitat and food icons report the current matching total. Unselected icons report how many birds would match after adding that icon. Include the other selections in its group and relax Only for that group, as the click would. Keep every other restriction active.
- Selected beak icons report the matching total. An unselected opposite direction previews the intersection, even from Only. Neither previews replacing all directions, and a direction selected from Neither previews replacing it. Keep other groups active.
- Counts overlap. Among the 12 pink Base Game birds, Forest shows 4, Grassland 7 and Wetland 6 before any habitat selection.

## Shared range control

Use one reusable template, CSS treatment and JavaScript controller. On wide screens show four controls across, reducing to two and then one on narrower screens. Place the heading and Reset above the track and the description below it, between the two steppers. The left stepper edits the minimum and the right edits the maximum. Between them, highlight the included interval on a horizontal track with two draggable handles. Show units and a short description such as **At least 5 VP**, **30–65 cm** or **Exactly 2 eggs**.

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

### Wingspan bonus presets

Offer two mutually exclusive shortcuts from the [bonus cards](../../../data/compendium/bonus_cards.json). **Passerine Specialist** sets the upper bound to 30 cm inclusive. **Large Bird Specialist** sets the lower bound to 66 cm because the condition is strictly over 65 cm. Keep the opposite endpoint at the catalog limit. Both presets include wildcards by default under the [flightless bird rule](../../../data/compendium/rules/americas-standard.md#flightless-birds). Selecting the active preset again resets only wingspan. Manual edits update the selected preset indicator.

## Food symbols, None and resource cost

Keep `food_cost` as the inherent cost for statistics per the [database design](database-design.md). At page initialization [bird_filters.js](../../../app/portal/static/portal/js/compendium/bird_filters.js) derives three independent properties from the original `payable_costs` without adding fields to the server response.

| Property | Derivation | Matching rule |
|---|---|---|
| Printed food symbols | Union of positive invertebrate, seed, fruit, fish, rodent, nectar and wild quantities across all alternatives. Count each type once. | Include requires containment. Only requires set equality. Wild represents an explicit wild symbol and never substitutes for a selected type. |
| No food (`none`) | True if at least one option uses no food tokens, including a free option or payment entirely in cards. | When selected, require this flag in addition to the printed-symbol test. When unselected, ignore the flag even in Only mode. |
| Resource totals | Sum quantities separately for each option. Each food token, card from hand or bird replaced on the board counts as one resource. A free option totals zero. | Any one total within the inclusive range qualifies. The total may come from a different alternative than the selected symbols. |

**None ONLY** requires a no-food option and an empty printed food set. **Rodent + None ONLY** requires exactly Rodent as the printed food set and at least one no-food option. Invertebrate ONLY corresponds to Food Web Expert, regardless of how many invertebrates the card costs.

| Bird | Alternatives | Expected searches |
|---|---|---|
| American Robin | One invertebrate or one fruit | Matches Invertebrate + Fruit, including Only, at exactly 1 resource. Fails exactly 2. |
| Eastern Imperial Eagle | Three rodents with any number replaced one-for-one by cards from hand | Matches Rodent ONLY and Rodent + None ONLY. Every alternative costs 3. |
| Red Kite | Rodent plus Wild, or one bird on the board | Matches Rodent + None in Include at exactly 1 or 2 resources. Fails Rodent ONLY because Wild is also printed. Matches Rodent + Wild ONLY even with the no-food alternative. |
| Griffon Vulture | Free | Matches None ONLY and exactly 0 resources. |

## Fit with the application

- Serve `/compendium/birds/` publicly and accept CSRF-protected POST requests at `/compendium/birds/details/` for the same-page detail grid. Keep HTTP handling in `portal/views/compendium.py`. Preserve existing search and profile routes.
- Use `get_bird_filter_options()` to prepare the ordered catalog in `portal/services/compendium/` from the [bird models](../../../app/portal/models/compendium/birds.py). Avoid per-bird queries. Embed data with Django’s `json_script` and derive the collection limit in JavaScript by counting Core birds once at initialization.
- Keep matching separate from rendering in `portal/static/portal/js/compendium/`. Use the Fetch API to submit the ordered matching codes and requested page. Keep the full collection in the browser between requests. Django validates and retrieves the submitted codes without reimplementing filter predicates.
- Validate the collection and page in `BirdCollectionForm` in `portal/forms/compendium.py`. Enforce the Core limit independently on the server. Reject empty, oversized, duplicate, or unknown codes and invalid pages. Validate membership with a lightweight code query. Slice the validated codes before calling [get_bird_cards()](../../../app/portal/services/compendium/bird_lookup.py) so only one page receives full relationship loading and presentation.
- Return a Django-rendered HTML fragment with the grid and pagination. Reuse the presentation builder and adapt the [bird card template](../../../app/portal/templates/portal/compendium/_bird_card.html) for multiple cards, including appropriate headings and [photograph credits and failure handling](bird-card-photographs.md) for dynamically inserted images. Confirm gallery display permissions before publication.

No schema changes or new dependencies are anticipated.

## Implementation status and acceptance checks

The original stage numbers remain useful for tracking scope. Numeric ranges and food matching were implemented ahead of the remaining categorical controls. Status describes the code, without implying runtime verification.

| Stage | Status | Scope |
|---|---|---|
| 1. Browsing foundation | Implemented | Landing page, JSON catalog, compact linked cards, ribbons and collapsible sections |
| 2. Interactive filtering | Implemented | Responsive panel, editions, colors, synchronized heading and summary counts, removable labels, reset and collection eligibility |
| 3. Detailed collection | Implemented | Validated requests, paginated fragments, profile links, photo handling, retries and stale response protection |
| 4. Categorical filters | Partial | Habitat, beak direction and nest filters implemented. Power categories and designations remain planned. |
| 5. Numeric ranges | Implemented | Shared controls for points, eggs and wingspan, including wildcard handling and bonus presets |
| 6. Payments and text | Partial | Independent resource cost and three-state food filtering implemented. Text search remains planned. |

### Verification

Use [browse tests](../../../app/portal/tests/test_bird_browse.py) and [collection tests](../../../app/portal/tests/test_bird_collection.py) for Django coverage. Check browser interactions separately. The following counts come from the current source snapshot and assume all unrelated filters are clear.

| Icon | First activation (Include) | Second (Only) | Third (Neutral) |
|---|---:|---:|---:|
| Invertebrate | 450 | 87 | 707 |
| Forest | 363 | 177 | 707 |
| No Food | 15 | 7 | 707 |
| Right | 390 | 387 | 707 |
| Left | 291 | 288 | 707 |

- Select Right ONLY and add Left. Expect Great Spotted Kiwi, Common Loon and Little Grebe. Remove Right to recover 291. Select Neither for 29, then Right for 390. Check that removed selections disappear from the summary.
- Check Bowl (153), Cavity (151), Ground (173), Platform (134), Wild (88) and No Nest (8). Bowl plus Wild gives 241. Wild plus No Nest gives 96. Confirm that removing the last nest restores 707. With No Food selected, toggling No Nest on and off should restore 15.
- Check the stacked and split layouts on either side of the 54rem panel breakpoint. Verify the six nests stay together, the range panels have natural heights and opening or closing Filter help preserves selections.
- Compare the two live counts after filtering, collapsing Filters, removing a label and resetting. Check that a screen reader announces the result once.

- Verify the examples above, including simultaneous exact food and habitat selections. Add and remove icons and confirm that only the edited group returns to Include. Check labels, tooltips, keyboard and touch behavior.
- Select Base Game and Teal for zero matches. Clear Teal to recover 180 eligible birds. European plus four promo packs gives 181, above the limit.
- Check that bulk actions preserve Base Game, keyboard navigation skips hidden cards and collapsing either panel preserves selections. Filtering leaves the URL unchanged and issues no catalog requests.
- Check zero values, coincident handles, blocked crossing, held buttons, invalid typed values, keyboard and touch dragging, and preset boundaries at 30/31 and 65/66 cm.
- Verify profile links, photo failures, a partial last page, the complete Core collection, rejected requests and retries. Changing filters during retrieval must prevent stale details from appearing. Reset all and refresh should each restore 707 birds.

### Remaining filter design

- **Power designations** — Offer Any, Include and Exclude independently for Predator, Flocking and Bonus Card.
- **Power categories** — Use an expandable checklist with a selected count, Any/All matching and a separate option for no assigned categories.
- **Text** — Place a search above Filters. After a short typing pause, match partial common names, scientific names, permanent codes or power phrases case-insensitively. Preserve Find a Bird’s accent handling and offer a blank-power choice.

## Scope exclusions

Individual mini-card selection, separate hummingbird cards, saved searches, comparisons, and aggregate statistics are outside this workflow.
