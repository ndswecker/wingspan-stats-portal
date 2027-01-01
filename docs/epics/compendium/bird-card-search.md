# Bird Compendium — Bird Card Search

*The services, form, views, and URL patterns are implemented. Templates, navigation, and client-side filtering are pending.*

## Goal

Give visitors a public entry point to the [Bird Compendium](epic-overview.md) and a way to find one bird at a time, even when they remember only part of its name. Visitors should be able to read the card, inspect its attributes, and share a direct link to the bird.

## Navigation and landing page

Add **Compendium** to the public navigation in `portal/base.html`. The link opens `/compendium/` for both signed-in and anonymous visitors.

The landing page introduces the Compendium and offers a navigation card for each available workflow. **Find a Bird** is the first workflow. Add links for browsing, comparison, and analysis as those features become available.

## Finding a bird by name

1. Choose **Find a Bird** on the Compendium landing page.
2. Type part of a common name or permanent bird code. For example, `kakapo` should suggest Kākāpō.
3. Review matches sorted by common name. Scientific names and card sets help distinguish results.
4. Select a suggestion with the mouse or keyboard. The selection stays on the current page until submission.
5. Press **Search** to open the bird's profile. The profile provides a fresh search control to find another bird.

## Bird profile

Present the bird in a card-like layout with its name, printed attributes, and full power text. Below it, provide a labeled table for inspecting the details.

| Group | Attributes |
|---|---|
| Identity | Common name, scientific name, card set |
| Placement and cost | Eligible habitats, food cost, alternative payment options |
| Scoring and nesting | Victory points, nest type, egg capacity |
| Physical attributes | Wingspan, beak direction |
| Powers | Power color, categories, Predator, Flocking, and Bonus Card designations |

Follow the [database design](database-design.md) for printed values. Display a wildcard wingspan as `*`, distinguish a Star nest from no nest, and keep each complete food payment option together.

## Public routes and view context

The [Compendium views](../../../app/portal/views/compendium.py) use templates under `portal/compendium/`. Register the fixed search path before the slug route in [urls.py](../../../app/portal/urls.py).

| Route | URL name | View | Template |
|---|---|---|---|
| `/compendium/` | `portal:compendium-home` | `compendium_home` | `home.html` |
| `/compendium/birds/search/` | `portal:bird-search` | `bird_search` | `bird_search.html` |
| `/compendium/birds/<slug:code>/` | `portal:bird-detail` | `bird_detail` | `bird_detail.html` |

- `compendium_home` supplies no additional context and performs no bird queries.
- `bird_search` supplies `search_form` and `bird_options` when rendering. It handles GET submissions from both pages.
- `bird_detail` calls `get_bird_card(code=code)` and supplies the resulting `BirdCardData` as `bird`, alongside an unbound `search_form` and `bird_options`. It translates `BirdCard.DoesNotExist` to HTTP 404 before loading options.

## Client-side filtering and Django form validation

### Load search options

Both pages will include `_bird_search_form.html`. Its context contains a `BirdSearchForm` and a `bird_options` list from `get_bird_search_options()`. One query returns dictionaries with `code`, `common_name`, `scientific_name`, and `card_set_name`, ordered by common name and then code.

The partial will embed the list with `{{ bird_options|json_script:"bird-options" }}`. Vanilla JavaScript parses the JSON once per page load. Typing and selecting require no network requests.

### Filter and select in the browser

- Prepare searchable copies of each common name and permanent code once per page load. Preserve the original values for display and submission.
- Apply the same normalization to those copies and to the query on each edit. Lowercase the text, apply Unicode NFD decomposition, remove combining marks and straight or curly apostrophes (`'`, `’`), collapse runs of hyphens and whitespace to one space, and trim surrounding spaces.
- Immediately suggest each bird once if either normalized field contains the normalized query. Preserve the supplied ordering and exclude scientific names from matching. Hide suggestions if the normalized query is empty. Show a message if a nonempty query has no matches.
- Show each match's common name, scientific name, and card set. Support keyboard and mouse selection.
- On selection, populate the visible query field with the common name and the hidden `bird` field with the permanent code. Wait for the visitor to submit the form.
- Clear the hidden code whenever the visitor edits the visible text. Typing an exact name alone does not select a bird.

### Validate on submission

[BirdSearchForm](../../../app/portal/forms/compendium.py) has one required hidden `ModelChoiceField` named `bird`. It validates the permanent code against `BirdCard.objects.all()` using `to_field_name="code"`. The visible HTML input has no name. Its text stays in the browser and requires no cross-field validation.

Both pages submit to `portal:bird-search` using GET.

- Without a `bird` parameter, display an unbound form even if unrelated parameters are present.
- For an empty or unknown code, render the bound form with fresh options. Display the hidden field's error beside the visible input. The server cannot restore the unsubmitted search text.
- For a valid code, redirect to `portal:bird-detail` using the validated model instance's code. Skip loading search options on the redirect.

## Backend architecture

Views and downstream services receive the same immutable bird data whether they request one card or a collection. Keep the Django models responsible for persistence. Once built, a card exposes all profile attributes without further database access.

Use two modules in `app/portal/services/compendium/`.

| Module | Responsibility |
|---|---|
| `bird_card_data.py` | Define the two dataclasses using only the Python standard library. |
| `bird_lookup.py` | Retrieve records, load relationships, and build the dataclasses through private helper functions. |

### Card data

Use display names for reference values and retain the stable card set code for filtering and grouping. Payment options need their own structure because each option combines several resource quantities.

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PayableCostData:
    invertebrate: int
    seed: int
    fish: int
    fruit: int
    rodent: int
    nectar: int
    wild: int
    card_in_hand: int
    card_on_board: int


@dataclass(frozen=True, slots=True)
class BirdCardData:
    code: str
    common_name: str
    scientific_name: str
    card_set: str
    card_set_code: str

    wingspan_cm: int | None
    beak_left: bool
    beak_right: bool

    victory_points: int
    egg_capacity: int
    nest_type: str | None
    habitats: tuple[str, ...]
    food_cost: int
    payable_costs: tuple[PayableCostData, ...]

    power_color: str
    power_text: str
    power_categories: tuple[str, ...]
    is_predator: bool
    is_flocking: bool
    has_bonus_card_power: bool
    flavor_text: str
```

### Shared query and stateless builder

All three card retrieval functions use `_bird_card_queryset() -> QuerySet[BirdCard]` to load the [bird relationships](../../../app/portal/models/compendium/birds.py).

- Use `select_related("card_set", "power_color", "nest_type")` for the three foreign keys, including the nullable nest type.
- Use ordered `Prefetch` objects for `habitats`, `power_categories`, and `payable_costs` so each tuple follows primary key order.

`_build_bird_card(bird: BirdCard) -> BirdCardData` maps one fully loaded record to the public representation. Copy scalar fields directly, preserve the stored spelling and case of related names, and take `card_set_code` from `bird.card_set.code`. Read the prefetched collections through `.all()` and materialize them as tuples. No builder instance or reference cache is needed.

- Preserve `None` for a wildcard wingspan or an absent nest. A Star nest retains its name. The template handles display formatting.
- Preserve an empty tuple for a bird with no power categories. The three boolean designations remain independent.
- Call `_build_payable_cost(cost: PayableCost) -> PayableCostData` once per payment row. Keep all nine quantities together, including zeros. Separate rows represent alternatives. An all-zero row is a valid free option.

### Individual and bulk retrieval

| Public function | Behavior |
|---|---|
| `get_bird_card(*, code: str) -> BirdCardData` | Resolve the exact permanent code with `.get(code=code)` and build one card. Let `BirdCard.DoesNotExist` propagate so the detail view can return HTTP 404. |
| `get_bird_cards(*, codes: list[str]) -> tuple[BirdCardData, ...]` | Load the requested codes in one batch with `.filter(code__in=codes)`. Index the results by code and use the same builder for each bird. Avoid calling the individual retrieval function in a loop. |
| `get_all_bird_cards() -> tuple[BirdCardData, ...]` | Build the full collection ordered by common name and then code. |

For a supplied list of codes:

- Preserve input order and keep the first occurrence of each code. An SQL `IN` lookup does not guarantee input order.
- Return `()` immediately for empty input.
- If any codes are missing, raise `BirdCard.DoesNotExist` identifying all missing codes. This makes incomplete comparisons visible to the caller.

### Verification targets

Check that `kakapo`, `Kākāpō`, and `KAKA` each suggest Kākāpō once. Verify that `goulds finch` and `Gould's Finch` find Gould’s Finch, and that `south-island-takahe` and `south  island takahe` find South Island Takahē. A query containing only spaces and hyphens should hide suggestions.

Check that typing `tit` suggests the Eurasian Blue Tit and that a substring found only in a scientific name does not produce a match. Verify in the browser's network panel that typing and selecting make no requests. From both pages, check keyboard selection, editing after selection, submission with an empty or invalid code, and redirection to the chosen profile.

Check that a card retrieved individually equals the same card retrieved in a batch. Cover absent nests, Star nests, wildcard wingspans, multiple habitats, empty power categories, and alternative and free payments. Test missing codes, duplicates, input order, and empty input separately.

Use Django query-count assertions to check the expected four queries for a successful single lookup and a nonempty successful batch, including a batch with several birds. Expect zero additional queries during construction from fully loaded records or subsequent access to the dataclasses.

## Implementation stages

1. **Backend** — Define the card data, retrieval services, lightweight search options, and single-field form.
2. **Views and routing** — Register the public landing, search, and profile views.
3. **Navigation and landing page** — Create the landing template and public navigation link.
4. **Search interface** — Create the search page, shared partial, and JavaScript filtering.
5. **Bird profile** — Display the card and attribute table with the shared search control. Verify direct links, redirects, validation errors, and unknown codes before enabling **Find a Bird**.

## Future attribute browsing

Keep multi-attribute filtering, comparison, and statistical analysis outside the first name lookup workflow. A later browsing workflow should let visitors combine filters, scan results, open a profile, and return to the same filtered collection.

- Which wetland birds can tuck cards?
- Which birds in the base game cost one food and hold at least four eggs?
- I remember a forest bird with a brown power that lets me draw cards. Which bird could it be?
