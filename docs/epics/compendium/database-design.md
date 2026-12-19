# Bird Compendium Database Design

## Purpose

Define how the existing PostgreSQL database will store card data for browsing, comparison, and statistical analysis.

## Data Sources

The initial sources are the `Birds`, `Bonus`, `Hummingbirds`, and `Goals` worksheets in `data/wingspan-20260128.xlsx`.

## Design Principles

- Preserve card identities across dataset updates.
- Keep shared card definitions independent of individual game results.
- All columns are non-nullable unless explicitly marked nullable. Text fields may contain empty strings where documented.

## Excluded Source Data

| Worksheet | Excluded from the initial schema |
|---|---|
| `Birds` | Swift Start, Automa ban, geographic regions, fan art variations, and bonus card eligibility columns |
| `Bonus` | Automa metadata and reference percentages |
| `Hummingbirds` | Bonus card eligibility columns |
| `Goals` | Automa scoring values and reverse-face references |

## CardSet

Each row represents a card set. The base game, expansions, and promotional packs have equal standing. A set can contain many bird cards, bonus cards, and round goals. Each `BirdCard`, `BonusCard`, and `RoundGoal` belongs to exactly one set.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable internal set identifier |
| `name` | String | Display name |
| `code` | Unique string | Individual set code from the workbook, such as `core` or `asia` |
| `description` | Nullable text | Brief description of the set |
| `release_year` | Nullable small integer | Year of publication |

### Initial card sets

Bird counts are derived from the associated `BirdCard` rows. The figures below reflect the initial workbook.

| Code | Name | Birds |
|---|---|---:|
| `core` | Base Game | 180 |
| `european` | European Expansion | 81 |
| `oceania` | Oceania Expansion | 95 |
| `asia` | Asia Expansion | 90 |
| `americas` | Americas Expansion | 111 |
| `promoUS` | United States | 25 |
| `promoEurope` | Europe | 25 |
| `promoAsia` | Asia | 25 |
| `promoNZ` | New Zealand | 25 |
| `promoCA` | Canada | 25 |
| `promoUK` | Great Britain | 25 |
| | **Total** | **707** |

## BonusCard

Each row represents one bonus card. Its only foreign key identifies the set that first introduced it. Reprints keep the same record and original set. For example, the `Bonus` worksheet lists Anatomist, Cartographer, and Photographer under `core, asia`. All three belong to `core` when filtering by set.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable internal bonus card identifier |
| `card_set_id` | Foreign key | References `CardSet.id` for the original release |
| `name` | String | Bonus card name |
| `condition` | Text | What qualifies for scoring |
| `scoring_text` | Nullable text | Scoring instructions from the `VP` column |
| `explanatory_text` | Nullable text | Additional rules and clarifications |

During data preparation, review source annotations, scoring variations, and Automa-specific cards individually. Store the curated card text as reference data. Any future eligibility checks or score calculations belong in application code.

## RoundGoal

Each row represents one end-of-round goal. The initial `Goals` worksheet contains 56 distinct goals across five sets.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable internal goal identifier |
| `card_set_id` | Foreign key | References `CardSet.id` for the set that introduced the goal |
| `title` | String | Original goal text, including bracketed icon tokens |
| `description` | Text | Plain-text explanation of what the goal counts |

During data preparation, preserve `Goal` (A) as the title, match `Set` (B) to `CardSet.code`, and supply a plain-text description.

For example, `[bowl] [bird] with [egg]` counts qualifying birds with at least one egg, while `[egg] in [bowl]` counts every egg on those birds.

## HummingbirdGroup

Each group can contain many hummingbird cards.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable group identifier |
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
| `id` | Integer, primary key | Stable benefit identifier |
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
| `id` | Integer, primary key | Stable internal hummingbird card identifier |
| `common_name` | String | Common name (A) |
| `scientific_name` | String | Scientific name (B) |
| `hummingbird_group_id` | Foreign key | References `HummingbirdGroup.id` |
| `hummingbird_benefit_id` | Foreign key | References `HummingbirdBenefit.id` |
| `beak_left` | Boolean | Qualifies for left-facing beak goals |
| `beak_right` | Boolean | Qualifies for right-facing beak goals |

Each card belongs to exactly one group and provides exactly one benefit. During data preparation, match `Group` (C) and `Benefit` (D) independently to their respective names, ignoring capitalization. Use the same [beak direction](#beak-direction) mapping as `BirdCard` for column E.

## PowerColor

Each `BirdCard` has exactly one `PowerColor`. Many cards can share the same color and activation timing. The individual ability stays in `BirdCard.power_text`.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable internal power color identifier |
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
| `id` | Integer, primary key | Stable nest type identifier |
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
| `id` | Integer, primary key | Stable internal card identifier |
| `card_set_id` | Foreign key | References `CardSet.id` |
| `common_name` | String | Common name |
| `scientific_name` | String | Scientific name |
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
| `id` | Integer, primary key | Stable habitat identifier |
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
| `id` | Integer, primary key | Stable category identifier |
| `name` | Unique string | Action name, such as Tucking or Caching |
| `description` | Nullable text | Definition of the action and when to assign the category |

### Classification rule

Assign a category for each beneficial result the power enables, including optional results. Keep costs, activation requirements, and trigger conditions in `BirdCard.power_text`. An action that enables another action also qualifies if it provides a benefit of its own.

- **Common Raven** gains food by discarding an egg. The egg is a cost, so only Gaining Food applies.
- **Andean Condor** draws a card when another player tucks a card. The other player's action is the trigger, so only Drawing Cards applies.
- **American Robin** tucks a card and then draws one. The tucked card also scores a point, so both Tucking and Drawing Cards apply.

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
| Special Placement | Modify how a bird occupies the player mat. |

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

Prepare a curated intermediate dataset manually from the workbook. This is where we resolve source inconsistencies, supply missing descriptions, assign power categories, and enumerate payment options.

A repeatable import script will populate and update the database from the curated dataset while preserving existing record identities and relationships. Flag missing records for review before removing them.

A separate specification will define the dataset format, preparation workflow, and how to match renamed cards across updates when the source lacks stable identifiers.
