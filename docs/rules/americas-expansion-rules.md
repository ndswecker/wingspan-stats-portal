# Wingspan · Americas Expansion

Source: [WS_AE_Rulebook_r12.pdf](WS_AE_Rulebook_r12.pdf), revision 12. This reading guide paraphrases the gameplay material on pages 1–11. Page numbers refer to the printed rulebook. Refer to the PDF for diagrams, card art and exact icon placement.

[Setup](#setup) · [Hummingbird actions](#hummingbird-actions) · [Scoring](#scoring) · [Nectar](#nectar) · [Bird rulings](#bird-rulings) · [Name bonuses](#name-bonuses)

## Setup

*Pages 1–2, 7*

Use the usual Wingspan setup with the expansions you choose. Americas adds 111 regular birds, 40 hummingbird mini cards, five double-sided goal tiles, eight bonuses, 15 eggs and additional nectar. Keep the hummingbird deck separate.

1. Put the garden in reach of everyone. Shuffle its deck, place it face down nearby and reveal one hummingbird on each of the five spaces.
2. Give each player an overlay on the left of the mat. Use the nectar side with Oceania. Draw a random hummingbird from the deck for each player’s grassland space.
3. Each player takes a random track, chooses either face and places five tokens, one on each starting space.

**Shorter game option.** Remove one action cube per player before play. The book suggests this especially for four or five players concerned about game length.

## Hummingbird actions

*Pages 3–5*

Finish a forest, grassland or wetland action by moving the cube past the row’s brown powers to the hummingbird space. The space determines what happens there. Playing a bird by itself does not activate this step.

| Row state | Required action | Result |
| --- | --- | --- |
| Empty | **Attract** the top exposed hummingbird from a garden space or draw from the deck. Put it in this row. | Take its lower-left benefit. |
| Occupied | **Return** the hummingbird to any garden space. It may cover another hummingbird. | Advance one step in the returned bird’s group or the group it covered. Choose one. |

The upper-left symbol identifies the track column. The five groups are **Bees & Mountaingems**, **Brilliants & Coquettes**, **Emeralds**, **Mangoes**, and **Topazes, Jacobins & Hermits**. For example, returning Sparkling Violetear on top of Crimson Topaz lets you advance Mangoes or Topazes.

### Benefits

Use the printed benefit on the attracted card. For the icon key see [page 3](WS_AE_Rulebook_r12.pdf#page=3).

| Benefit | Resolve |
| --- | --- |
| Bird | Draw one bird card. |
| Nectar | Gain one nectar from supply. |
| Egg | Lay one egg on a bird in your preserve. |
| Row-dependent | Forest gives one food from the feeder, grassland one egg, wetland one bird card. |
| Track | Advance any one token by one space. |

### Extra actions and limits

- Landing on a marked extra-action space grants another attract or return in **any** habitat. Check that row’s occupancy again.
- If a move would take a token beyond the top, leave it there and advance another token of your choice.
- Never attract a bird returned earlier that turn. You may attract and subsequently return the same bird in a turn if you have enough actions.
- An attraction needs an empty hummingbird slot. You cannot displace its occupant.

### Garden maintenance

Refill empty garden spaces at turn end. At the round’s tray reset, discard **all** hummingbirds in the garden and refill it. Shuffle hummingbird discards into a new deck when the draw pile runs out.

## Scoring

*Pages 2, 5–6 and 8*

At game end, add the printed values for **all five** tokens as a separate track score. Include losses. The example on page 5 totals four points from 1 + 2 + 3 − 3 + 1. The scorepad identifies unused food as the tiebreaker.

### When a miniature counts as a bird

| Question | Rule |
| --- | --- |
| Bird or space counts | A miniature on the mat counts as a bird in that habitat and preserve. An unoccupied hummingbird slot counts as empty. Only miniatures can occupy these slots. |
| Playing or discarding | Attracting and returning are distinct actions. Neither triggers a play or discard requirement. Attracting earns no Asia Duet token. Common Buzzard cannot cover a miniature. |
| Printed values | Zero bird points, zero food cost, zero egg capacity, all habitats, no power (white). Names count for name bonuses. |
| Wingspan | Treat as smaller than every wingspan criterion and every other bird in the preserve. |
| Storage | No eggs, cached food or tucked cards can go on a miniature. |

These rules apply only to the expansion’s mini cards. Use the original printed cards for Anna’s, Ruby-throated and Black-chinned Hummingbirds.

### Round goals

| Goal | Green side | Blue side |
| --- | --- | --- |
| One hummingbird group | Compare advancement in the indicated column. Moving at least once qualifies even at zero or negative points. | Read that token’s point value instead of counting moves. |
| Hummingbird points | Sum all track tokens. | Use the best single token’s value. |
| Total egg limits | Sum printed capacities on all your birds. | Divide that sum by five and round down. |
| Different bird values | Count distinct printed values, including zero for a miniature in your preserve. | Count the same distinct values. |

The [local goal records](../../data/compendium/round_goals.json) also identify two tiles by printed bird value. Count either odd values (1, 3, 5, 7, 9) or even values (0, 2, 4, 6, 8). Miniatures in your preserve qualify for even.

## Nectar

*Page 7*

Hummingbirds can supply nectar even when Oceania is absent. When playing a bird, nectar can replace any standard food. Two food tokens can also pay a nectar requirement. Nectar satisfies an any-food payment, including an egg-action upgrade. If a power names a particular food, use that food.

- **Americas without Oceania.** Unused nectar carries over. Do not put spent nectar on the mat or score habitat majorities.
- **With Oceania.** Use its additional nectar rules, including round cleanup and spent areas. See [Oceania, pages 2–3](WS_OE_Rulebook_r9.pdf#page=2).

## Bird rulings

*Pages 9–10*

Resolve teal powers up to once per round, beginning with that round’s starting player and following turn order. Resolve yellow powers once after the fourth round’s end steps. Choose the order of your own powers within each timing window. Neither timing triggers pink powers.

Specific icon names and the Hornero’s placement cost below use the [local bird records](../../data/compendium/birds/americas.json) to supplement the PDF text layer.

| Birds | Ruling |
| --- | --- |
| Blue-headed Parrot | If the drawn cost contains both seed and fruit, choose one. Gain only one token. |
| Ruddy Ground Dove, Yellow-headed Caracara | Rerolling all dice counts as a reset, whether from a power, a voluntary reroll or an empty feeder. |
| Rufous Hornero | Its eggs mark the first empty slots and help pay egg costs when playing there. They are excluded from egg totals and the spaces remain empty. If a bird moves there and another space is open in the row, move the marker ahead to make room. |
| Greater Rhea, Orinoco Goose, Peruvian Sierra-Finch, Smooth-billed Ani | Adjacent means immediately above, below, left or right. Exclude diagonals. |
| Yellow-headed Caracara, Plain Chachalaca, Barred Antshrike, Paradise Tanager | Check the feeder immediately after the roll, before the active player takes food. Gain or cache from supply without removing dice. Cache at most one per activation. A uniform roll cannot be forced to reset again by this effect. |
| Correndera Pipit, Red-crested Cardinal, Ultramarine Grosbeak | A second play must be legal and leave no gap in its row. |
| Firewood-gatherer, Horned Guan | “Firewood” does not qualify as a color. The guan’s horn qualifies it for Anatomist. |
| Greater Rhea, Titicaca Grebe, Western Rockhopper Penguin | The flightless asterisk is wild for wingspan checks, including predation and ordered sequences. |

## Name bonuses

*Page 11*. These are the lists printed for Americas. Apply the specific bird exceptions on page 10.

- **Colors** — Amethyst, Banana, Black, Blue, Cinnamon, Clay-colored, Crimson, Ferruginous, Fire, Gilded, Gold, Gray, Hyacinth, Orange, Purple, Red, Ruby, Ruddy, Rufescent, Rufous, Scarlet, Snowy, Teal, Topaz, Turquoise, Ultramarine, Vermilion, Violet, White, Yellow.
- **Geography** — Altamira, Amazon, America, Andes, Antioquia, Brazil, Chiloé, Grassland, Inca, Jamaica, Marsh, Meadow, Neotropic, Oasis, Orinoco, Peru, Savanna, Sierra, South, Titicaca, Tropic.
- **Body parts** — Beak, Belly, Bill, Breast, Brow, Cap, Collar, Crest, Crown, Ear, Foot, Head, Leg, Nape, Neck, Tail, Throat, Tuft, Wattle, Wing.
