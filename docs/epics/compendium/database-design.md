# Bird Compendium Database Design

## Purpose

Define how the existing PostgreSQL database will store card data for browsing, comparison, and statistical analysis.

## Data Sources

The curated JSON files in `data/compendium/` are the source of truth for the [Compendium import](data-import.md). The original source material comes from the `Birds`, `Bonus`, `Hummingbirds`, and `Goals` worksheets in `data/wingspan-20260128.xlsx`.

## Design Principles

- Preserve the codes of card sets, cards, and round goals across dataset updates.
- Database-generated primary keys identify rows within the current refresh and may change on every import.
- Keep shared card definitions independent of individual game results.
- All columns are non-nullable unless explicitly marked nullable. Text fields may contain empty strings where documented.

## Excluded Source Data

| Worksheet | Excluded from the initial schema |
|---|---|
| `Birds` | Swift Start, Automa ban, geographic regions, fan art variations, and bonus card eligibility columns |
| `Bonus` | Automa compatibility (C) and reference percentages (G) |
| `Hummingbirds` | Bonus card eligibility columns |
| `Goals` | Automa scoring values (C–F), reverse-face references (G), and physical tile pairings |

## CardSet

Each row represents a card set. The base game, expansions, and promotional packs have equal standing. A set can contain many bird cards, bonus cards, and round goals. Each `BirdCard`, `BonusCard`, and `RoundGoal` belongs to exactly one set.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal set identifier |
| `name` | String | Display name |
| `code` | Unique string | Individual set code from the workbook, such as `core` or `asia` |
| `description` | Nullable text | Brief description of the set |
| `release_year` | Nullable small integer | Year of first physical publication |

### Initial card sets

Bird counts are derived from the associated `BirdCard` rows. The figures below reflect the initial workbook.

| Code | Name | Birds |
|---|---|---:|
| `core` | Base Game | 180 |
| `european` | European Expansion | 81 |
| `oceania` | Oceania Expansion | 95 |
| `asia` | Asia Expansion | 90 |
| `americas` | Americas Expansion | 111 |
| `promoUS` | Birds of the United States | 25 |
| `promoEurope` | Birds of Continental Europe | 25 |
| `promoAsia` | Birds of Asia | 25 |
| `promoNZ` | Birds of New Zealand | 25 |
| `promoCA` | Birds of Canada | 25 |
| `promoUK` | Birds of Great Britain | 25 |
| | **Total** | **707** |

## BonusCard

Each row represents one bonus card. Its only foreign key identifies the set that first introduced it. Reprints keep the same record and original set. For example, the `Bonus` worksheet lists Anatomist, Cartographer, and Photographer under `core, asia`. All three belong to `core` when filtering by set.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal bonus card identifier |
| `code` | Required unique slug, up to 150 characters | Permanent identifier for dataset records and bonus card URLs |
| `card_set_id` | Foreign key | References `CardSet.id` for the original release |
| `name` | String | Bonus card name without source annotations |
| `is_automa` | Boolean, defaults to `False` | Identifies a card specific to Automa play |
| `condition` | Text | What qualifies for scoring |
| `scoring_text` | Nullable text | Scoring instructions from `VP`, with a fallback to `condition` during preparation |
| `explanatory_text` | Nullable text | Additional rules and clarifications |

Store the curated card text as reference data. Any future eligibility checks or score calculations belong in application code.

## RoundGoal

Each row represents one end-of-round goal. The initial `Goals` worksheet contains 56 distinct goals across five sets.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal goal identifier |
| `code` | Required unique slug, up to 150 characters | Permanent identifier for dataset records and round goal URLs |
| `card_set_id` | Foreign key | References `CardSet.id` for the set that introduced the goal |
| `title` | String | Original goal text, including bracketed icon tokens |
| `description` | Text | Plain-text explanation of what the goal counts |

Each goal stands on its own, including Oceania’s `no goal`. The admin allows entry of `code` when creating a goal and makes it read-only afterward.

## HummingbirdGroup

Each group can contain many hummingbird cards.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal group identifier |
| `name` | Unique string | Group name |
| `description` | Nullable text | Description of the group |

### Initial groups

- Bees & Mountaingems
- Mangoes
- Emeralds
- Topazes, Jacobins, & Hermits
- Brilliants & Coquettes

## HummingbirdBenefit

Many hummingbird cards can provide the same benefit.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal benefit identifier |
| `name` | Unique string | Benefit name |
| `description` | Nullable text | Explanation of the benefit |

### Initial benefits

- Advance
- Nectar
- Egg
- Card
- Row

## HummingbirdCard

Each row represents one of the 40 hummingbird cards in the `Hummingbirds` worksheet. Hummingbirds are a separate game component with their own groups and benefits. All 40 originate in Americas, so this table has no foreign key to `CardSet` or `BirdCard`.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal hummingbird card identifier |
| `code` | Required unique slug, up to 150 characters | Permanent identifier for dataset records and hummingbird card URLs |
| `common_name` | String | Common name (A) |
| `scientific_name` | String | Scientific name (B) |
| `ebird_species_code` | String, blank allowed | Curated eBird profile code, independent of photo availability |
| `macaulay_asset_id` | String, blank allowed | Numeric identifier of the selected Macaulay Library photograph, stored as text |
| `photographer` | String, blank allowed | Photographer's credited name, preserving accents and spelling |
| `hummingbird_group_id` | Foreign key | References `HummingbirdGroup.id` |
| `hummingbird_benefit_id` | Foreign key | References `HummingbirdBenefit.id` |
| `beak_left` | Boolean | Qualifies for left-facing beak goals |
| `beak_right` | Boolean | Qualifies for right-facing beak goals |

The shared [external reference rules](#external-references) apply to this table. Each card belongs to exactly one group and provides exactly one benefit. The admin allows entry of `code` when creating a card and makes it read-only afterward.

## PowerColor

Each `BirdCard` has exactly one `PowerColor`. Many cards can share the same color and activation timing. The individual ability stays in `BirdCard.power_text`.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal power color identifier |
| `name` | Unique string | Power color name |
| `activation_timing` | String | Short label for when the power activates |
| `description` | Nullable text | General explanation of how the power works |

### Initial power colors

| Name | Activation timing | Description |
|---|---|---|
| White | When Played | Resolve the power, if any, when playing the bird. |
| Brown | When Activated | Activate the power when taking the habitat action. |
| Pink | Once Between Turns | Activate at most once between your turns when another player meets the stated condition. |
| Teal | Round End | Resolve the power at the end of each round. |
| Yellow | Game End | Resolve the power at the end of the game. |

The initial workbook has six birds with both `Color` and `Power text` blank, including American Woodcock. During data preparation, assign these cards to White and leave `BirdCard.power_text` blank.

## NestType

Each bird card has at most one printed nest type. Many cards can share the same nest type.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal nest type identifier |
| `name` | Unique string | Display name |
| `description` | Nullable text | Description of the nest type and any special rules |

### Initial nest types

| Name | Description |
|---|---|
| Ground | A nest on the ground. |
| Bowl | A bowl-shaped nest. |
| Cavity | A nest inside a hollow or cavity. |
| Platform | A nest built on a platform. |
| Star | A wildcard that counts as any nest type when checking eligibility. |

Map the workbook's `wild` value to Star during data preparation. Count Star separately in printed nest statistics. The application includes Star birds when evaluating a specific nest requirement.

For example, the Belted Kingfisher has a Star nest and an egg capacity of 4. The Common Cuckoo has no nest, so its `nest_type_id` is NULL and its `egg_capacity` is 0. There is no separate “No nest” record.

## BirdCard

Each row represents one distinct playable bird card definition. The catalog does not model species or alternate printings as separate entities. Use `food_cost` for card-level statistics. It records the inherent food cost from the workbook's `Total food cost` column, even when a power lets a player spend less food.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal card identifier |
| `card_set_id` | Foreign key | References `CardSet.id` |
| `code` | Required unique slug, up to 150 characters | Permanent identifier for dataset records and bird profile URLs |
| `common_name` | String | Common name |
| `scientific_name` | String | Scientific name printed on the card |
| `ebird_species_code` | String, blank allowed | Curated eBird profile code, independent of photo availability |
| `macaulay_asset_id` | String, blank allowed | Numeric identifier of the selected Macaulay Library photograph, stored as text |
| `photographer` | String, blank allowed | Photographer's credited name, preserving accents and spelling |
| `power_color_id` | Foreign key | References `PowerColor.id` |
| `power_text` | Text | Printed power description. Blank when the card has no action. |
| `is_predator` | Boolean | Predator designation (column F) |
| `is_flocking` | Boolean | Flocking designation (column G) |
| `has_bonus_card_power` | Boolean | Bonus card power designation (column H) |
| `nest_type_id` | Nullable foreign key | References `NestType.id`. NULL when the card has no nest. |
| `egg_capacity` | Small integer | Maximum number of eggs the card can hold |
| `victory_points` | Small integer | Printed victory points |
| `wingspan_cm` | Nullable small integer | Wingspan in centimeters. NULL is reserved for wildcard wingspans. |
| `beak_left` | Boolean | Qualifies for left-facing beak goals |
| `beak_right` | Boolean | Qualifies for right-facing beak goals |
| `flavor_text` | Text | Informational text printed on the card |
| `food_cost` | Small integer | Inherent food cost |

The Predator, Flocking, and Bonus Card designations default to `False` and can overlap. During data preparation, map each independently from the `Birds` worksheet. Use `True` for `X` and `False` for a blank cell.

These designations are independent of `PowerCategory`. The Golden Eagle and American Robin both tuck cards, but only the American Robin has the Flocking designation. Eligibility for a particular bonus card is separate from `has_bonus_card_power`.

### External references

The [BirdCard photographs](bird-card-photographs.md) design adds the same three non-nullable string columns to `BirdCard` and `HummingbirdCard`. Initialize existing rows with empty strings in the migration. A check constraint on each table requires the asset ID and photographer to be either both empty or both populated. The species code can be empty independently. The permanent `code` still identifies the card. External references do not change printed names, profile slugs or game attributes.

### Permanent bird codes

Assign `code` once when adding a bird to the curated JSON dataset. Generate it from the common name while retaining spelling, accents, and normalized punctuation in `common_name`.

1. Lowercase the name and normalize accented letters to their ASCII equivalents.
2. Remove straight and typographic apostrophes. Replace runs of other characters outside `a–z` and `0–9` with a single hyphen, then trim leading and trailing hyphens.
3. Validate that the code matches `^[a-z0-9]+(-[a-z0-9]+)*$`, fits within 150 characters, and is unique across all sets. Resolve collisions during preparation, for example by appending a lowercase set code to the new bird's slug.

For example, `Cooper's Hawk` becomes `coopers-hawk` and `Kākāpō` becomes `kakapo`.

Keep the stored JSON code when correcting or changing a bird’s name so its profile URL remains stable across refreshes.

### Wildcard wingspans

During data preparation, map an explicit asterisk (`*`) in the `Wingspan` column to `NULL` and reject missing or invalid values. Display a wildcard as `*`.

Exclude wildcard wingspans from numerical statistics such as the mean, median, minimum, and maximum. For gameplay eligibility, the application treats a wildcard as any required wingspan, including a value that fits an ascending or descending sequence.

### Beak direction

Both fields default to `False`. A card qualifies once per direction, even when several birds face the same way. During data preparation, apply this mapping to `Beak direction` in `Birds` (Z) and `Hummingbirds` (E). Derive the display label from the two flags.

| Workbook value | `beak_left` | `beak_right` | Display label |
|---|---|---|---|
| `L`, `LL` | True | False | Left |
| `R` | False | True | Right |
| `N` | False | False | Neither |
| `LR` | True | True | Both |

## Habitat

Each row represents a habitat on the player mat.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal habitat identifier |
| `name` | Unique string | Habitat name |
| `description` | Nullable text | Description of the habitat and its associated action |

### Initial habitats

| Name | Description |
|---|---|
| Forest | Gain food. |
| Grassland | Lay eggs. |
| Wetland | Draw bird cards. |

## BirdCardHabitat

This table links `BirdCard` and `Habitat` in a many-to-many relationship. Each bird card is eligible for one or more habitats. Each row records one eligible habitat for one card, and each pair must be unique. Actual placement during a game is outside the scope of this table.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Eligibility record identifier |
| `bird_card_id` | Foreign key | References `BirdCard.id` |
| `habitat_id` | Foreign key | References `Habitat.id` |

During data preparation, create one row for each habitat column marked `X` in the `Birds` worksheet. For example, the American Robin has two rows (Forest and Grassland). The Alpine Swift has three (Forest, Grassland, and Wetland).

## PowerCategory

Each row describes a general action a bird's power enables. `PowerColor` describes when the power activates, and `BirdCard.power_text` retains the exact quantities, conditions, and instructions.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Internal category identifier |
| `name` | Unique string | Action name, such as Tucking or Caching |
| `description` | Nullable text | Definition of the action and when to assign the category |

### Classification rule

Read the full power and classify each direct benefit, including optional benefits and benefits for other players. Review each assignment manually. Keywords and the Predator, Flocking, and Bonus Card flags alone do not determine categories. Keep costs, activation requirements, and trigger conditions in `BirdCard.power_text`. An action that enables another action also qualifies if it provides a benefit of its own.

- **Common Raven** gains food by discarding an egg. The egg is a cost, so only Gaining Food applies.
- **Andean Condor** draws a card when another player tucks a card. The other player's action is the trigger, so only Drawing Cards applies.
- **American Robin** tucks a card and then draws one. The tucked card also scores a point, so both Tucking and Drawing Cards apply.
- **Common Loon** qualifies for Drawing Cards even when only another player draws.
- **Ferruginous Pygmy-Owl** tucks and caches. Food placed directly on a bird counts as Caching. Gaining Food requires a separate gain.
- **Qupanuaq** tucks cards and draws bonus cards. Assign Tucking and Drawing Bonus Cards. Drawing Cards applies to ordinary bird cards.
- **Eastern Imperial Eagle** and **Red Kite** both offer Alternative Payment and turn the payment into a tucked card, so Tucking also applies.
- **Alpine Swift** grants an additional habitat action. Assign only Additional Actions. The possible outcomes of that action depend on the player mat.
- **Long-Tailed Tit** occupies two spaces and qualifies for Special Placement. Replacing a bird in a single space, as Red Kite does, does not qualify.

### Initial power categories

| Name | Description |
|---|---|
| Tucking | Tuck bird cards behind birds. |
| Caching | Cache resources on birds. |
| Drawing Cards | Obtain bird cards. |
| Laying Eggs | Place new eggs on birds. |
| Gaining Food | Obtain food resources. |
| Drawing Bonus Cards | Obtain bonus cards. |
| Playing Birds | Play additional birds. |
| Moving Birds | Relocate birds between habitats or player mats. |
| Moving Eggs | Redistribute existing eggs. |
| Repeating Powers | Repeat, copy, or activate another bird's power. |
| Modifying Scoring | Modify scoring or goal contributions. |
| Alternative Payment | Enable alternative payment methods for playing a bird. |
| Hummingbird Interaction | Attract, return, or manipulate hummingbirds. |
| Additional Actions | Perform additional habitat actions. |
| Special Placement | Occupy two spaces on the player mat. |

## BirdCardPowerCategory

This table links `BirdCard` and `PowerCategory` in a many-to-many relationship. Each row assigns one category to one bird card. Each pair must be unique. A card with no power action has no rows here.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Assignment identifier |
| `bird_card_id` | Foreign key | References `BirdCard.id` |
| `power_category_id` | Foreign key | References `PowerCategory.id` |

The Ferruginous Pygmy-Owl can tuck a bird card and then cache food. Its two assignments are shown by name for readability.

| Bird card | Power category |
|---|---|
| Ferruginous Pygmy-Owl | Tucking |
| Ferruginous Pygmy-Owl | Caching |

## PayableCost

Each `BirdCard` has one or more `PayableCost` rows. Each row describes one complete payment option. Resources in the same row are paid together. Separate rows represent alternatives. The combination of `bird_card_id` and all nine resource quantities must be unique.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Payment option identifier |
| `bird_card_id` | Foreign key | References `BirdCard.id` |
| `invertebrate` | Small integer | Invertebrates |
| `seed` | Small integer | Seeds |
| `fish` | Small integer | Fish |
| `fruit` | Small integer | Fruit |
| `rodent` | Small integer | Rodents |
| `nectar` | Small integer | Nectar |
| `wild` | Small integer | Wild food symbols |
| `card_in_hand` | Small integer | Bird cards paid from the player's hand |
| `card_on_board` | Small integer | Birds replaced on the player's mat |

Resource quantities default to zero. A bird that costs nothing has an explicit all-zero row. The application interprets power conditions and general substitution rules.

### Payment examples

Each option separated by “or” represents a separate `PayableCost` row. Unlisted quantities are zero.

| Bird | `BirdCard.food_cost` | Payment options |
|---|---:|---|
| Turkey Vulture | 0 | No resources |
| American Robin | 1 | 1 invertebrate or 1 fruit |
| American Avocet | 3 | 2 invertebrates and 1 seed |
| Red Kite | 2 | 1 rodent and 1 wild food or 1 bird on the mat |
| Eastern Imperial Eagle | 3 | 3 rodents or 2 rodents and 1 card from hand or 1 rodent and 2 cards from hand or 3 cards from hand |

## Data Preparation and Maintenance

Keep the original workbook unchanged. Prepare and review the intermediate JSON manually before importing it. Resolve source inconsistencies, supply missing descriptions, classify powers, and enumerate payment options during preparation.

### Reference data

Prepare these files under `data/compendium/reference/` before the records that depend on them.

| File | Model | Initial records |
|---|---|---:|
| `card_sets.json` | CardSet | 11 |
| `power_colors.json` | PowerColor | 5 |
| `nest_types.json` | NestType | 5 |
| `habitats.json` | Habitat | 3 |
| `power_categories.json` | PowerCategory | 15 |
| `hummingbird_groups.json` | HummingbirdGroup | 5 |
| `hummingbird_benefits.json` | HummingbirdBenefit | 5 |

Use reference codes in JSON and omit database IDs. Preserve the exact case of `CardSet.code`, including `promoUS` and `promoUK`. The database stores `CardSet.code`, `BirdCard.code`, `BonusCard.code`, `HummingbirdCard.code`, and `RoundGoal.code`. For the other six reference files, lowercase snake_case codes identify entries within the file. The importer maps each reference code to the newly created row in memory. Names remain unique within each of these six tables.

### JSON and text conventions

- Save each file as a UTF-8 array of objects with four-space indentation, consistent field order, and readable Unicode. Use native JSON integers, booleans, and `null` where applicable.
- Trim surrounding whitespace and normalize line endings while retaining intentional line breaks. Convert `---` to an em dash and use typographic quotation marks and apostrophes where appropriate.
- Preserve wording, capitalization, diacritics, numbers, and bracketed icon tokens such as `[card]` exactly. Review suspected source errors individually before correcting them.

### Bonus card file

Prepare all 60 records from the `Bonus` worksheet in `data/compendium/bonus_cards.json`, sorted by `name`. The initial dataset contains 55 standard cards and 5 Automa-specific cards.

| JSON field | Preparation rule |
|---|---|
| `code` | Generate a permanent kebab-case slug from the cleaned name using the [bird code rules](#permanent-bird-codes). Check uniqueness across all bonus cards and retain the code when the name changes. |
| `name` | Read column A. Remove bracketed annotations such as `[automa]` and `[swift_start_asia]`, then trim whitespace. |
| `card_set` | Take the first comma-separated value in column B, trim it, and match it to `CardSet.code`. |
| `is_automa` | Check the original column A before removing annotations. Set `true` only for cards marked `[automa]` and `false` for all others. Ignore column C. |
| `condition` | Copy column D, preserving gameplay icons and intentional line breaks. |
| `scoring_text` | Copy column E as text, preserving variations such as Anatomist’s `6/7`. If the trimmed value is empty or exactly `-`, copy the prepared `condition` verbatim. |
| `explanatory_text` | Copy column F. Use `null` when blank. |

The scoring fallback applies to the four Americas hummingbird specialists and all five Automa-specific cards. All 60 initial records have populated `scoring_text`, while the database column remains nullable.

Bird Feeder illustrates how a card marked compatible with Automa in column C remains a standard card.

```json
[
    {
        "code": "bird-feeder",
        "name": "Bird Feeder",
        "card_set": "core",
        "is_automa": false,
        "condition": "Birds that eat [seed]",
        "scoring_text": "5 to 7 birds: 3; 8+ birds: 7",
        "explanatory_text": "Any bird with a [seed] symbol. The bird may also eat other kinds of food."
    }
]
```

### Hummingbird card file

Prepare all 40 records from the `Hummingbirds` worksheet in `data/compendium/hummingbird_cards.json`, sorted by `common_name`. Omit the bonus eligibility columns (F–H). Each object contains exactly ten fields. Place the three external references immediately after `scientific_name`. Hummingbird records have no `card_set` key.

| JSON field | Preparation rule |
|---|---|
| `code` | Generate a permanent kebab-case slug from `common_name` using the [bird code rules](#permanent-bird-codes). Check uniqueness within `HummingbirdCard` and retain the code when the name changes. |
| `common_name` | Copy column A, preserving spelling and diacritics. |
| `scientific_name` | Copy column B, preserving spelling and capitalization. |
| `ebird_species_code` | Use the [reconciled code](#ebird-taxonomy-reconciliation) or `null` if unresolved. |
| `macaulay_asset_id` | Store the selected asset ID as a digit string or `null`. |
| `photographer` | Store the credited name with the asset ID or `null` when no photo is selected. |
| `hummingbird_group` | Match column C to a name in `reference/hummingbird_groups.json` and store its code. |
| `hummingbird_benefit` | Match column D to a name in `reference/hummingbird_benefits.json` and store its code. |
| `beak_left`, `beak_right` | Convert column E to two explicit booleans using the [beak direction mapping](#beak-direction). |

Match group and benefit names independently, ignoring capitalization. Verify that each resolves to exactly one reference entry.

```json
[
    {
        "code": "amethyst-woodstar",
        "common_name": "Amethyst Woodstar",
        "scientific_name": "Calliphlox amethystina",
        "ebird_species_code": "amewoo1",
        "macaulay_asset_id": null,
        "photographer": null,
        "hummingbird_group": "bees_and_mountaingems",
        "hummingbird_benefit": "nectar",
        "beak_left": true,
        "beak_right": false
    }
]
```

### Round goal file

Prepare one JSON array in `data/compendium/round_goals.json`. Include all 56 distinct goals from column A of the `Goals` worksheet. Verify the initial counts against the workbook (16 core, 10 European, 8 Oceania, 12 Asia, and 10 Americas).

| JSON field | Preparation rule |
|---|---|
| `code` | Assign a short, permanent code manually. Verify uniqueness across all round goals. |
| `card_set` | Match `Set` (B) to the exact code in `reference/card_sets.json`. |
| `title` | Copy `Goal` (A) verbatim, including bracketed icons, capitalization, punctuation, shorthand, and mathematical symbols. |
| `description` | Write a plain-text explanation of what to count. Identify the unit, qualifying conditions, and any exceptions that affect the count. |

Use lowercase kebab-case matching `^[a-z0-9]+(-[a-z0-9]+)*$`. Aim for two to four words, allowing longer codes when needed for clarity. Spell out small numbers, use consistent terms for related goals, and omit articles and prepositions unless they clarify the scoring criteria. Preserve exact thresholds. Keep the original code when revising a title or description.

| Worksheet title | Code |
|---|---|
| `[bird] in [forest]` | `forest-birds` |
| `[egg] in [forest]` | `forest-eggs` |
| `[bird_with_tucked_card] birds with tucked cards` | `tucked-card-birds` |
| `[bird] worth >4 [feather]` | `birds-over-four` |
| `[bird] worth ≤3 [feather]` | `birds-under-four` |
| `no goal` | `no-goal` |
| `[duet_token] in [forest]` | `forest-duet-tokens` |
| `Birds worth EVEN points (0, 2, 4, 6, 8)` | `even-point-birds` |

These two goals illustrate why the description must distinguish counting birds from counting eggs.

```json
[
    {
        "code": "bowl-birds-with-eggs",
        "card_set": "core",
        "title": "[bowl] [bird] with [egg]",
        "description": "Count each bird with a bowl or star nest that holds at least one egg. Count each qualifying bird once."
    },
    {
        "code": "bowl-eggs",
        "card_set": "core",
        "title": "[egg] in [bowl]",
        "description": "Count every egg on birds with bowl or star nests."
    }
]
```

Review ambiguous descriptions individually before import, especially egg sets across habitats, food costs, duet token pairs and fewest-token goals, hummingbird symbols, and the blue-side egg capacity calculation.

### Bird card files

Prepare one file per set at `data/compendium/birds/<card_set_code>.json`, sorted by `common_name`. Review each set individually during preparation. Every import loads the complete collection. Use the 20 representative birds as spot checks within their own sets, without maintaining a separate pilot file.

The American Robin illustrates the complete record format.

```json
[
    {
        "code": "american-robin",
        "common_name": "American Robin",
        "scientific_name": "Turdus migratorius",
        "card_set": "core",
        "ebird_species_code": "amerob",
        "macaulay_asset_id": null,
        "photographer": null,
        "power_color": "brown",
        "power_text": "Tuck 1 [card] from your hand behind this bird. If you do, draw 1 [card].",
        "is_predator": false,
        "is_flocking": true,
        "has_bonus_card_power": false,
        "nest_type": "bowl",
        "egg_capacity": 4,
        "victory_points": 1,
        "wingspan_cm": 43,
        "beak_left": false,
        "beak_right": true,
        "flavor_text": "Robins have been known to roost in groups of a hundred thousand or more.",
        "food_cost": 1,
        "habitats": ["forest", "grassland"],
        "power_categories": ["tucking", "drawing_cards"],
        "payable_costs": [
            {"invertebrate": 1},
            {"fruit": 1}
        ]
    }
]
```

Include every field shown. Use `null` for an absent nest or a wildcard wingspan. For a bird with no action, such as American Woodcock, use `"white"` for `power_color`, `""` for `power_text`, and `[]` for `power_categories`.

Each distinct code in `habitats` or `power_categories` produces one linking row. Require at least one habitat. Keep both arrays and all payment options on the bird record so the importer can populate the related tables directly.

The three external reference keys are required on every standard bird record, immediately after `card_set`. Use `null` for unknown values and strings for populated values. See the [import rules](data-import.md#external-references-for-both-card-types) for validation and the [curation workflow](bird-card-photographs.md#curation-workflow) for adding or removing a photograph.

### eBird taxonomy reconciliation

Choose a useful representative profile for each card. During initial preparation, compare the printed scientific and common names with the local eBird Taxonomy v2026 CSV. For comparison only, ignore common-name case, punctuation, spacing and diacritics and treat grey and gray alike. Prefer agreement on both names. For a single-name match, review the other name and the card's geographic context. For splits, use the regional species when clear, a suitable combined code when available, or a representative species. A parent species is sufficient for a subspecies card.

The completed v2026 reconciliation identified 747 distinct codes across 12 source files. These results guide the initial population of the JSON fields.

| Dataset | Both names exact | Common name normalized, scientific name exact | Scientific name only | Common name only | Alternative or parent species | Total |
|---|---:|---:|---:|---:|---:|---:|
| Standard birds (11 files) | 468 | 163 | 47 | 22 | 7 | 707 |
| Hummingbirds (1 file) | 17 | 23 | 0 | 0 | 0 | 40 |
| Total | 485 | 186 | 47 | 22 | 7 | 747 |

All 40 hummingbirds matched unique species in Trochilidae by exact scientific name. The 23 common-name differences involved capitalization alone. No hummingbird required an override or shared a code with a standard card.

Use the unique matching species for the first four match categories except for the three standard card overrides below. The last seven rows resolve the remaining standard cards.

| Wingspan card | Selected eBird entry | Code | Reason |
|---|---|---|---|
| Barn Owl | American Barn Owl | `brnowl` | North American base game |
| Yellow Warbler | Northern Yellow Warbler | `yelwar1` | Card describes migration |
| Willet | Saltmarsh/Prairie Willet | `willet1` | Combined entry covers the original species |
| Common Little Bittern | Little Bittern | `litbit1` | Alternative name |
| Northern Goshawk | Eurasian Goshawk | `norgos1` | European expansion |
| Australian Zebra Finch | Zebra Finch | `zebfin2` | Parent species of the Australian form |
| Gould’s Finch | Gouldian Finch | `goufin3` | Alternative name in the card text |
| Major Mitchell’s Cockatoo | Pink Cockatoo | `pincoc1` | Alternative name |
| Greater Snow Goose | Snow Goose | `snogoo` | Parent species |
| New Zealand Fairy Tern | Fairy Tern | `faiter2` | Parent species |

The other reviewed splits retain the scientific-name match, including Veracruz Wren (`runwre2`), Common Squirrel-Cuckoo (`squcuc1`), Garden Sunbird (`olbsun31`) and New Zealand Pipit (`auspip3`). Across both datasets, the resulting 746 species entries and one combined `slash` entry are a preparation baseline. Verify the Willet link works as a visitor destination. Counts and external-code uniqueness are not import constraints. Preserve curated codes across refreshes and edit the source record when a better association is found. Leave future unresolved codes `null`.

### Payment options in JSON

Each object in `payable_costs` represents one complete [payment option](#payablecost). Include only resources with positive integer quantities. Omitted resources default to zero. Keep the inherent `food_cost` from column Y. The markers in columns W and X need no separate fields.

| Bird | `food_cost` | `payable_costs` |
|---|---:|---|
| Turkey Vulture | 0 | `[{}]` |
| American Avocet | 3 | `[{"invertebrate": 2, "seed": 1}]` |
| Red Kite | 2 | `[{"rodent": 1, "wild": 1}, {"card_on_board": 1}]` |
| Eastern Imperial Eagle | 3 | `[{"rodent": 3}, {"rodent": 2, "card_in_hand": 1}, {"rodent": 1, "card_in_hand": 2}, {"card_in_hand": 3}]` |

Use `[{}]` only for a bird with an inherent food cost of zero. The empty object creates one all-zero row. A missing array, `null`, or `[]` leaves the bird without a payment option and fails dataset validation.

### Representative checks

| What to review | Birds |
|---|---|
| Free, either/or, and combined food costs | Turkey Vulture, American Robin, American Avocet, Common Starling |
| Payments using cards from hand or the mat | Eastern Imperial Eagle, Red Kite |
| Wildcard wingspan, blank power, and absent nest | Emu, American Woodcock, Common Cuckoo |
| Both beak directions and neither direction | Common Loon, Ferruginous Pygmy-Owl |
| Additional action versus two-space placement | Alpine Swift, Long-Tailed Tit |
| Overlapping designations and bonus card draws | Qupanuaq |
| Accents, apostrophes, and permanent codes | Tūī, Gould’s Finch |
| Moving birds, moving eggs, modifying scoring, and hummingbird interaction | Yellow-Breasted Chat, Greater Snow Goose, Greylag Goose, Altamira Oriole |

### Review and updates

Before accepting each set, compare its records with the workbook and the [initial card counts](#initial-card-sets). Check that each card belongs to the file’s set, bird codes are globally unique and valid, reference codes resolve, and field types and missing values follow the rules above. Check for duplicate links and payment options. Review ambiguous powers and alternative payments individually.

The [import process](data-import.md) replaces all rows in the 14 Compendium tables in one transaction. Review omissions before importing. A successful refresh removes records absent from the JSON and overwrites changes made only in Django admin.

Revisit the refresh strategy before adding foreign keys from game results or other external records to Compendium tables. Permanent codes keep URLs stable, but they do not preserve foreign keys to regenerated rows.
