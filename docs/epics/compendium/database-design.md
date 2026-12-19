# Bird Compendium Database Design

## Purpose

Define how the existing PostgreSQL database will store card data for browsing, comparison, and statistical analysis.

## Data Sources

The initial source is the `Birds` worksheet in `data/wingspan-20260128.xlsx`.

## Design Principles

- Preserve card identities across dataset updates.
- Keep shared card definitions independent of individual game results.

## CardSet

Each row represents a set from the workbook's `Set` column. The base game, expansions, and promotional packs have equal standing. Each set can contain many cards, and every `BirdCard` belongs to exactly one set.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable internal set identifier |
| `name` | String | Display name |
| `code` | Unique string | Exact value from the workbook's `Set` column |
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

## PowerColor

Each `BirdCard` has exactly one `PowerColor`. Many cards can share the same color and activation timing. The individual ability stays in `BirdCard.power_text`.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable internal power color identifier |
| `name` | Unique string | Power color name |
| `activation_timing` | Required string | Short label for when the power activates |
| `description` | Nullable text | General explanation of how the power works |

### Initial power colors

| Name | Activation timing | Description |
|---|---|---|
| White | When Played | Resolve the power, if any, when playing the bird. |
| Brown | When Activated | Activate the power when taking the habitat action. |
| Pink | Once Between Turns | Activate at most once between your turns when another player meets the stated condition. |
| Teal | Round End | Resolve the power at the end of each round. |
| Yellow | Game End | Resolve the power at the end of the game. |

The initial workbook has six birds with both `Color` and `Power text` blank, including American Woodcock. Assign these cards to White and leave `BirdCard.power_text` blank.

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

Map the workbook's `wild` value to Star during import. Count Star separately in printed nest statistics. The application includes Star birds when evaluating a specific nest requirement.

For example, the Belted Kingfisher has a Star nest and an egg capacity of 4. The Common Cuckoo has no nest, so its `nest_type_id` is NULL and its `egg_capacity` is 0. There is no separate “No nest” record.

## BirdCard

Each row represents one playable bird card. Use `food_cost` for card-level statistics. It records the inherent food cost from the workbook's `Total food cost` column, even when a power lets a player spend less food.

| Column | Type | Meaning |
|---|---|---|
| `id` | Integer, primary key | Stable internal card identifier |
| `card_set_id` | Required foreign key | References `CardSet.id` |
| `common_name` | String | Common name |
| `scientific_name` | String | Scientific name |
| `power_color_id` | Required foreign key | References `PowerColor.id` |
| `power_text` | Text | Printed power description. Blank when the card has no action. |
| `nest_type_id` | Nullable foreign key | References `NestType.id`. NULL when the card has no nest. |
| `egg_capacity` | Required small integer | Maximum number of eggs the card can hold |
| `victory_points` | Small integer | Printed victory points |
| `wingspan_cm` | Nullable small integer | Numeric wingspan in centimeters |
| `flavor_text` | Text | Informational text printed on the card |
| `food_cost` | Small integer | Inherent food cost |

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
| `bird_card_id` | Required foreign key | References `BirdCard.id` |
| `habitat_id` | Required foreign key | References `Habitat.id` |

During import, create one row for each habitat column marked `X` in the `Birds` worksheet. For example, the American Robin has two rows (Forest and Grassland). The Alpine Swift has three (Forest, Grassland, and Wetland).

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
| `bird_card_id` | Required foreign key | References `BirdCard.id` |
| `power_category_id` | Required foreign key | References `PowerCategory.id` |

The Ferruginous Pygmy-Owl can tuck a bird card and then cache food. Its two assignments are shown by name for readability.

| Bird card | Power category |
|---|---|
| Ferruginous Pygmy-Owl | Tucking |
| Ferruginous Pygmy-Owl | Caching |

## PayableCost

Each `BirdCard` has one or more `PayableCost` rows. Each row describes one complete payment option. Resources in the same row are paid together. Separate rows represent alternatives.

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

## Data Maintenance

Imports should be repeatable and preserve existing references. Flag missing cards for review before removing any records.

## Open Design Questions

- How should the catalog distinguish a species, a playable card, and an alternate printing?
- How can an import recognize a renamed card when the workbook provides no stable card identifier?
- How should the catalog preserve a special wingspan (`*`) separately from missing data?
