# Wingspan unified ruleset specification

**Stage 2 · Draft for editorial review**

This document defines what the Compendium should say about a particular game of Wingspan. It combines the published rules into one sequence of play. The conditions beside each rule tell an editor when that rule belongs in the sequence. They also let a reader trace an answer back to the relevant printing.

[Applicability](#applicability) · [Setup](#setup) · [Turns](#turns) · [Food and nectar](#food-and-nectar) · [Bird powers](#bird-powers) · [Hummingbirds](#hummingbirds) · [Duet](#duet) · [Flock](#flock) · [Round end](#round-end) · [Scoring](#scoring) · [Worked configurations](#worked-configurations) · [Sources](#sources)

## Applicability

A player's “version” means the cards, components, game mode and options in use. The publication date alone cannot determine the rules. A player using the original board can encounter a game-end power from a later bird pack.

The baseline is multiplayer tabletop Wingspan. Rules shared across sets apply even when the original deck is absent, as in standalone Asia Duet. The [source key](#sources) identifies the editions covered. Steam is a selection example. These sources do not establish which combinations a particular software release supports or how it handles every interaction.

### What determines the answer?

| Question | Information needed | Consequence |
| --- | --- | --- |
| What could appear? | Included bird decks and packs, bonus cards, goals and exclusions | Determines relevant cards, timing windows, examples and exceptions. |
| Which actions are available? | Mat in use, feeder dice, Oceania nectar rules, Americas hummingbird components | Determines printed upgrades, nectar handling and the last step of a row action. |
| Who acts and how are goals scored? | Standard with green or blue goals, two-player Duet, or six- or seven-player Flock | Use exactly one mode's turn and scoring rules. Adding Asia cards alone leaves the mode unchanged. |
| What is different this game? | Teaching setup, optional removals, shortened game and the current goal tile | Apply the specific change only to its subject. For example, removing two ravens leaves the nectar rules intact. |

For ordinary expansion play, assume the expansion's standard components accompany it. Preserve explicit component choices where the sources allow them. Oceania permits its mat on its own. Having that mat alone does not establish that the game uses nectar dice, an opening nectar token or spent-nectar scoring. See O 1–3.

### Combining rules

1. Begin with the shared rule for the action or question.
2. Include a mechanic once if any active source supplies it. The first expansion to introduce a mechanic has no special priority. Include the timing explanation for possible cards, then resolve only cards actually in play.
3. Apply component and mode changes to the affected step. For instance, Flock changes how tied nectar ranks pay out while Oceania still determines which tokens qualify.
4. Apply a named bird, goal or bonus exception only when its own conditions are met. Preserve unrelated costs, timing and limits.
5. Apply explicit corrections to the scope they correct. If the sources leave an interaction unresolved, identify the missing ruling instead of choosing whichever book is newest.

The complete reference retains each labeled alternative. For a specific game, keep the applicable steps in order and omit irrelevant branches. Keep a link to the applicable exception from its general rule. If the configuration is unknown, state the condition that changes the answer. This document does not prescribe a storage format, page layout or navigation system.

### Which mechanics are present?

| Evidence in the game | Include | Do not infer from this alone |
| --- | --- | --- |
| Teal bird in a selected deck | Round-end timing before goals | European cards or European goals |
| Yellow bird in a selected deck | Game-end timing after the last goal | Oceania nectar rules |
| Americas hummingbird module | Mini cards, garden, track, nectar benefits | Nectar dice, expiration or majority points |
| Oceania nectar rules | Starting nectar, nectar dice in normal setup, spending, expiration and majority scoring | Hummingbird actions |
| A power mentioning nectar | The card’s actual condition, including availability | A new way to generate nectar |
| A flightless wingspan symbol | Wild wingspan comparisons | A zero wingspan |
| Asia deck | Its powers, cards and bonuses | Duet placements or simultaneous turns |

**Current catalog evidence.** The [European deck](../../data/compendium/birds/european.json) contains teal powers and the [Oceania deck](../../data/compendium/birds/oceania.json) contains yellow powers. Asia, Americas and each of the six local promotional packs contain both. The [British pack](../../data/compendium/birds/promoUK.json) alone supplies European Stonechat (teal) and Tawny Owl (yellow). These are observations about this catalog, not restrictions on future sets.

## Setup

*C 2 · A 1–5, 15–16 · E 2 · O 1–2 · M 2, 7*

1. Combine the chosen bird decks and shuffle. Deal three face up in the tray. Shuffle the selected bonuses separately. Set out shared food and eggs. Roll five dice into the feeder. [Flock](#flock) divides decks, trays and dice between two groups.
2. Set the goal board for the chosen mode. Select four random goals, one per round. Use the red-corner goals for [Duet](#duet). For Standard, green compares ranks and blue awards points per item. Europe recommends green for its goals.
3. Give each player a mat, eight cubes in one color, five bird cards, two bonus cards and one of each standard food. Keep any five of the ten birds and food combined. Choose one bonus, considering the opening birds and food together. Discard the rest.
4. Choose a starting player at random and give them the token. In Flock align the dial. Complete the relevant setup changes below before the first turn.

| Condition | Setup change |
| --- | --- |
| Oceania | Use the new mats and five nectar dice, subject to the Flock split. Give each player one nectar **after** choosing the five opening items. Optionally omit Common Raven and Chihuahuan Raven for balance. |
| Americas | Prepare the [garden, overlays and tracks](#hummingbirds). For the optional shorter game remove one action cube per player before play. |
| Asia mixed with core | The three updated name bonuses can replace the originals. Asia recommends omitting Historian because its birds have no personal names. Flock excludes Historian. |
| Duet Swift-Start lesson | Use the guides’ assigned hands and food in place of free selection. Starting player uses guide A. Follow the guided turns. Including teaching cards in a shuffled deck does not itself select the lesson. |

## Turns

*C 2 · A 4, 6–9 · O 3 · M 4–5*

Play four rounds. Proceed clockwise from the starting player until all players have spent their cubes. [Flock](#flock) changes who acts together. Spend one cube on one action. Repeating an action is allowed.

### Play a bird

Choose a bird in hand and a printed habitat with room. Place the cube above the leftmost open column in that row. The five columns normally cost **0, 1, 1, 2, 2 eggs** respectively. Pay eggs from birds and food from personal supply. Pay the full cost unless an explicit exception applies. See [food substitutions](#food-and-nectar) and [alternative plays](#alternative-plays).

Place the bird, move the cube left and optionally resolve its white power. A play in Duet earns a [map placement](#duet). Playing a bird does not activate the row or produce a hummingbird action.

### Activate a habitat

Use the leftmost exposed action space even in an empty row. Read the benefits and exchanges from the mat in use. The egg prices above columns apply only to playing birds.

| Row | Base effect | Standard optional exchange where printed |
| --- | --- | --- |
| Forest | Gain one food per selected [feeder die](#food-and-nectar). | Discard one bird from hand for one more die. |
| Grassland | Distribute eggs among your birds within their limits. Lose excess eggs. | Spend one food to lay one more egg. |
| Wetland | Choose each draw from the deck or a visible card. | Discard one egg for one more draw. |

On the Oceania mat, columns two and four offer a reset before the main benefit. Pay one food to reset the forest feeder or refresh the wetland tray. Follow printed order and limits.

Move the cube right to left across the row, optionally resolving [brown powers](#bird-powers). With the Americas module, finish with a [hummingbird action](#hummingbirds) in that habitat. Leave the cube in the row for round-end checks.

Refill empty tray spaces at turn end, unless an effect explicitly resets or refills earlier. Reshuffle face-up discards when the deck empties. Hands have no size limit and may be private or public. Food supplies are public. Use substitutes if physical eggs or food run short.

## Food and nectar

*C 2, 6–7 · A 6–7 · O 2–3 · M 7, 9–10*

### Feeder and supply

Take a die out of the feeder for each ordinary feeder gain. Choose one food on a split face. A supply gain uses no die. Reset immediately when empty. Before gaining from the feeder, including an “if available” power, you may reroll all five if the remaining dice show one identical face. A lone die qualifies. A split face is distinct from either single face.

For reset-triggered cards, any reroll of all dice qualifies. Check the new faces immediately, before the active player takes food. For example, Yellow-headed Caracara caches at most one matching token from supply without removing a die or forcing another reset (M 9–10).

### Paying food

Standard foods are invertebrate, seed, fish, fruit and rodent. A slash offers alternatives, a crossed circle means no food cost and a wild symbol accepts any food. Only when playing a bird may two food stand in for one required food.

When nectar is available, it can replace a standard food to play a bird, pay an any-food power or buy an action upgrade. It cannot replace a specific food named by a power. Two ordinary food can pay a printed nectar requirement. That payment produces no spent nectar. Do not trade away nectar in a two-for-one conversion.

### What happens to nectar?

| Question | Americas without Oceania nectar rules | Oceania nectar rules, including with Americas |
| --- | --- | --- |
| Where can it come from? | Hummingbird benefits | Opening grant, nectar dice and applicable powers or benefits |
| Where does a spent token go? | General supply | Spent area of the row where the bird was played, or the activated row for an any-food ability or upgrade |
| What happens at round end? | Keep unused nectar. | Return unused personal nectar after teal powers. Leave spent and cached nectar in place. |
| Does spending score? | No | [Score each habitat](#nectar-majorities) separately. |

A reference to nectar does not add it to the feeder. For example, [North Island Kōkako](../../data/compendium/birds/promoNZ.json) checks for fruit or nectar actually available there. A hummingbird giving nectar from supply does not change the dice.

## Bird powers

*C 6–12 · E 2, 4–10 · O 3, 5–11 · A 12–13 · M 9–10*

Powers are optional. Follow the individual card for costs, targets and quantities. Resolve a conditional benefit only after paying its prerequisite.

| Timing | Window |
| --- | --- |
| White, when played | Once when the bird enters play. Birds without powers count as white where the rule specifies it. |
| Brown, when activated | Right to left during the corresponding row action. |
| Pink, once between turns | A qualifying opponent action can trigger each power once between your turns. See [Flock](#flock) for simultaneous play. |
| Teal, round end | After everyone finishes, before the goal. Begin with the round’s starting player and proceed in turn order. Choose the order of your own teal powers. |
| Yellow, game end | Once after the fourth round’s goal and applicable cleanup, before final totals. Choose the order of your own yellow powers. |

Teal and yellow effects do not trigger pink powers. A power that repeats another bird’s brown power may target either side in the same row if allowed by the card. The repeated effect belongs to its source bird. For example, a repeated self-tuck goes under that bird.

### Common rulings

| Mechanic | Shared rule and exceptions |
| --- | --- |
| Eggs and nests | Never exceed printed capacity. Star nests can satisfy platform, bowl, cavity or ground requirements, even for multiple powers in a turn. A single star cannot fill multiple places within one set. A power explicitly requiring the star symbol still requires it. |
| Tucking | Place the card face down under the specified bird. Count it as a tucked card, not another bird in the row. |
| Caching | Food placed on a bird normally cannot be spent. Coal Tit and Eurasian Nuthatch permit spending their own caches. Even these caches are outside the personal supply for supply goals (E 5). |
| Predation | Compare wingspans exactly as printed. Equality fails a strict less-than test. Wedge-tailed Eagle instead requires over 65 cm. For powers rolling dice outside the feeder, leave them outside and use the card’s reward limit (C 11, E 9, O 9). |
| Flightless birds | An asterisk in the wingspan position satisfies wingspan conditions on powers and bonuses, including ordered sequences (O 3, M 10). |
| Adjacency | Only immediately above, below, left and right count. Exclude diagonals (O 3, M 9). |
| Movement | A rightmost-only mover qualifies even when alone. Eggs travel with it. Continue activating the original row. Movement does not trigger a play (C 12, A 10). |

### Alternative plays

- **Pay with cards.** For birds such as Bonelli’s Eagle, replace only the indicated food with hand cards and tuck those cards. This counts as tucking and successful predation (E 9).
- **Play over another bird.** Common Buzzard and similar European powers waive food and eggs. Tuck the old bird, retain prior tucks and discard eggs. This also counts as tucking and successful predation. Southern Cassowary instead pays food and discards the replaced bird with its contents (E 9, O 10).
- **Sideways placement.** Pay the lower egg cost when covering two spaces. Count one bird but both occupied spaces for filled columns. In column five forgo the power (E 10).
- **Extra play.** Pay normal costs except explicit waivers. The new bird may resolve its white power. A teal bird added by the four-action round-end effect can resolve in that window. A game-end play may use an eligible yellow power but cannot reopen teal timing (E 10, O 10).

## Hummingbirds

*Americas module · M 2–6, 8*

Deal one miniature face up to each of five garden spaces from a separate shuffled deck. Put an overlay on each mat, nectar side up with Oceania. Deal a random miniature to each grassland. Each player chooses a side of a random track and puts one token on each of its five starts.

At the end of a habitat action, check the corresponding miniature slot.

- **Empty — attract.** Take the top exposed miniature from a garden space or the top of the deck. Place it in the row and take its printed benefit. A row benefit gives one feeder food in forest, one egg in grassland or one card in wetland. Other icons give a card, nectar, an egg or a step on any track.
- **Occupied — return.** Put the miniature on any garden space. Advance one step in the group of the returned bird or the bird it covered.

A marked extra action can use any habitat. At the top, redirect an excess step to another token. Never bump an occupant or attract a bird returned earlier this turn. Attracting and then returning it is allowed. Refill empty garden spaces at turn end. When the garden resets, discard all its cards, including covered ones, and refill. Reshuffle discards when necessary.

Miniatures count as birds in their habitat, including for name bonuses. They have zero points, food cost and egg capacity, all habitats, no power and a wingspan below every threshold. An empty miniature slot counts as empty. Regular birds cannot occupy these slots. Miniatures cannot hold eggs, caches or tucks. Attract and return are distinct from play and discard, so attracting earns no Duet placement. Regular hummingbird cards retain their printed rules.

## Duet

*Exactly two players using the Duet map · A 2, 10, 14 · M 6*

Put a token on each of the 15 bird spaces per mat. Each play, including additional and overlay plays, grants a placement. Moving a bird or attracting a miniature grants none. Use substitutes if needed.

Choose an unclaimed map space in the habitat actually used. Match its nest, food paid, beak direction or wingspan band (below 50 cm or at least 50 cm). Star nests match any nest. Take any printed egg, card or feeder benefit. Instead of claiming a space, place the token in reset. On a later turn remove it to reset the tray or feeder.

- A two-for-one payment matches the food it produced. Wild nectar matches the food it replaced. Nectar paid as required nectar matches any map food.
- Greylag Goose, Cetti’s Warbler and Eurasian Green Woodpecker allow two placements on different spaces. Either or both may go to reset. A sideways bird grants only one.

See [round goals](#round-goals) for starting-player changes and [final scoring](#final-scoring) for connected groups.

## Flock

*Six or seven players using Flock · A 3, 11, 13–14*

Players compete individually. Form fixed groups of three and three or three and four. Use the matching dial faces, seat players in dial color order and align the star with the starting player. Split the shuffled bird deck between groups. Each has a tray and five dice. With Oceania each group uses two nectar and three ordinary dice. Share the supplies, bonus deck and four standard goals on the Flock board.

Both active players act simultaneously. Wait for both to finish before turning the dial clockwise. With seven players, when the two edge players of the larger group act together, resolve sequentially and refill the tray between turns if needed. Star acts first in rounds one and three, non-star in two and four. In the usual seven-player sequence the player to the starting player’s right takes the leftover turn alone in rounds two and four.

- Use only your group’s tray and dice. Other-player effects can cross groups. Left and right follow seating. Emu can distribute its group’s seeds across the table.
- Pink powers reset when you become active and cannot trigger while you are active. Either group can trigger them while you are inactive.
- For shared benefits, the other active player waits until their own turn finishes, including when resolving sequentially. Ordered choices use separate pools per group. The other group starts with its active player after their turn, or its next starting player if nobody there is active.
- Apply friendly ties to [goals](#round-goals) and [nectar](#nectar-majorities). Pass the starting token left and realign the star.

## Round end

*C 2 · E 2 · O 2–3 · A 4, 14–15 · M 5, 9*

Use this order once every player has finished. Keep cubes where played through the goal check.

| Order | When applicable | Instruction |
| --- | --- | --- |
| 1 | Teal powers in play | Resolve [round-end powers](#bird-powers). |
| 2 | Oceania nectar rules | Return unspent personal nectar. Preserve caches and spent areas. |
| 3 | Every round | Resolve the [current goal](#round-goals), including any No Goal exception. |
| 4 | Preparing another round | Remove remaining cubes from mats. Replace the entire bird tray and reset the Americas garden if present. Determine the next starting player by mode. |
| 5 | Round four | Resolve eligible yellow powers once, then [score](#final-scoring). Do not rescore the goal when a yellow power changes the board. |

**Final cleanup differs by printing.** Oceania page 2 clears cubes and refreshes the tray before yellow powers even in round four. Americas page 5 pairs garden reset with tray reset. Asia pages 4 and 14 proceed directly from the final goal to game-end powers. Follow the explicit Oceania sequence when using its rules. For other mixed editions where a last tray or garden reset affects play, retain the source distinction pending clarification. All agree on scoring the final goal before yellow powers.

### Round goals

| Context | Award | Next starting player |
| --- | --- | --- |
| Standard green | Require at least one qualifying item. Rank players by quantity. Tied players pool the places occupied, divide evenly and round down. Skip consumed ranks. Fourth and below score zero. | Next clockwise |
| Standard blue | One point per item up to five, after any tile-specific calculation. | Next clockwise |
| Duet | Leader receives the printed points, other player zero. Both receive full points on a tie. | Second place, or switch on a tie |
| Flock | Use printed Flock places. Ties receive full points each. Next distinct total receives the next rank. | Next clockwise, then align dial |

Each player commits one cube even at zero. **No Goal** skips the award and retains the cube, giving one more action in each remaining round (O 11). A tie for first on a standard 5/2/1 goal gives three each and leaves third available. Never apply that calculation to friendly ties.

### Counting the target

- Count birds and eggs separately. A bird with three eggs counts once for birds with eggs and three times for eggs. For sets across habitats use the smallest egg total among the three rows (C 3).
- For European goal doubles, double a qualifying bird only for the round goal. Do not double eggs, printed points or bonuses. Count a slash food choice once for food-cost totals (E 3, 10).
- For beak goals, Wrybill counts left, Common Loon either direction and Great Crested Grebe once for left. Count Play a Bird cubes from the action row, not every bird placed by powers (O 11).
- For a hummingbird group, any advancement qualifies even at zero or negative points. Blue uses the token value. For total hummingbird points, green sums all five and blue uses the best token. For egg limits, blue divides total capacity by five and rounds down. Miniatures can supply a distinct printed value of zero (M 8).

## Scoring

### Bonus cards

*C 4–5 · E 2 · O 4–5 · A 15–16 · M 10–11*

Score every retained bonus using its printed thresholds. Use the printed characteristics requested by the bonus. A seed-or-fruit bird can qualify for both food bonuses regardless of payment. A habitat specialist must have only that habitat printed. Count the birds with enough eggs at game end, not eggs laid earlier. A wingspan of exactly 65 cm fails “over 65” and 30 cm qualifies for “30 or less.”

Use the relevant [core name lists](core-rules-appendix.md#names-page-4) and additions from [Europe](europe-expansion-rules.md#bonus-cards), [Oceania](oceania-expansion-rules.md#bonus-cards) and [Americas](americas-expansion-rules.md#name-bonuses). Oceania page 4 corrects Europe page 2. **Honey does not count for Photographer**, even when playing without Oceania. The correction is editorial, not a nectar option. Firewood-gatherer does not qualify through “firewood.” Horned Guan qualifies for Anatomist, while Mistletoebird does not qualify through “toe.”

For Data Analyst use a consecutive ascending or descending run in the stated habitat. Equal wingspans are allowed. Mechanical Engineer requires sets of four nest types with no reuse. Site Selection Expert checks each column independently for a same-type pair or trio. See [Oceania bonus scoring](oceania-expansion-rules.md#bonus-cards) for thresholds.

### Nectar majorities

*Only with Oceania nectar scoring · O 3 · A 11*

Rank spent tokens separately in each habitat. Require at least one there. Award five points for most and two for second. Sum across habitats. Outside Flock, pool occupied places and round down. In Flock, use friendly ties.

**Example.** Three players spent 4, 4 and 1 in a single habitat. Under standard rules they receive 3, 3 and 0. Under Flock rules the same three totals, with all other players at zero, earn 5, 5 and 2.

### Final scoring

*C 2 · A 5, 14 · O 3 · M 2, 5–6*

| Include | Category | Count |
| --- | --- | --- |
| Always | Birds | Printed points of face-up birds on the mat |
| Always | Bonus cards | Points earned on retained bonuses |
| Always | Round goals | Sum of awards recorded over four rounds |
| Always | Eggs | One per actual egg on birds. Exclude Rufous Hornero placeholders (M 9). |
| Always | Cached food | One per token remaining on birds |
| Always | Tucked cards | One per card tucked under birds |
| Oceania scoring | Nectar | Sum of the three [habitat awards](#nectar-majorities) |
| Duet | Connected tokens | One per token in your single largest group connected along printed map lines |
| Americas module | Hummingbird track | Sum the five final token values, including negatives. For example, 1 + 2 + 3 − 3 + 1 gives 4. |

Highest total wins. Compare **unused food tokens** among tied leaders. If still tied, share victory. Asia page 5 clarifies the shorter wording on core appendix page 2. Do not add cached points or spent nectar to personal food for this comparison.

## Worked configurations

These examples are editorial checks for a future wiki. They specify the expected answer to a player’s question and make no claim about Steam availability.

| Selected game | Question | Expected answer |
| --- | --- | --- |
| Core alone | What happens after the last turn? | Score the goal. No teal, yellow, garden or nectar steps. |
| Core and Europe | Can a teal power help me win this round’s goal? | Yes. Resolve it before scoring, while cubes are still present. |
| Core and British Birds | When do European Stonechat and Tawny Owl activate? | Stonechat at round end and Owl at game end. Both timing rules apply without adding nectar. |
| Core and Asia, Standard | Do I place a map token? | No. Asia cards alone do not select Duet. |
| Standalone Asia, Duet | Who starts after a tied goal? | Both score and the starting token changes hands. No original deck required. |
| Core and Americas | I have unused nectar. Do I lose it? | Keep it. Include track scoring. Omit nectar majority scoring. |
| Core, Americas and Oceania | Same question | Return personal nectar after teal powers. Keep spent and cached tokens. Both track and nectar awards apply. |
| Asia Duet with Americas and Oceania | Does attracting a miniature earn a map placement? | No. Its presence can count for bird totals. Score the connected group, hummingbird track and spent nectar independently. |
| Flock with Oceania | Two players tie for most nectar. Is second available? | Yes. Both receive five and the next qualifying rank receives two. |
| Core and New Zealand pack, ordinary dice | Can Kōkako take nectar from supply? | No. Its feeder condition still requires an available die. |
| Core and Oceania with No Goal in round one | How many cubes start round two? | Eight under normal setup. No cube was committed in round one. |

## Sources

The letters in each section refer to printed pages in these editions. The linked Markdown guides retain detailed card groups and exceptions for further reading. Published text takes precedence over a transcription. A local catalog entry can establish which powers are present in the project, but it cannot independently verify a missing printed symbol.

| Key | Reference | Primary coverage |
| --- | --- | --- |
| C | [Core appendix r17](core-rules-appendix.md) | Quick reference, goals, bonuses and core powers |
| E | [European Expansion r4](europe-expansion-rules.md) | Teal timing, new goals, exceptions and supplemental Automa rules |
| O | [Oceania Expansion r9](oceania-expansion-rules.md) | Mats, nectar, yellow timing, bonuses and corrections |
| A | [Asia r9](asia-expansion-rules.md) | Shared turn rules, scoring, Duet and Flock |
| M | [Americas r12](americas-expansion-rules.md) | Hummingbirds, nectar without Oceania and card clarifications |

### Boundaries and unresolved questions

- The core source is an appendix. Asia supplies fuller shared instructions. Neither establishes all historical printings. A full core rulebook and edition-specific errata would strengthen that coverage.
- The separate Automa rulebook is absent. [European solo amendments](europe-expansion-rules.md#automa) alone are insufficient to produce a solo rule sequence.
- The [catalog design](../epics/compendium/database-design.md) omits Swift Start classification. Keep the core deck’s ten teaching cards distinct conceptually from using a guided lesson. Independent filtering needs a verified card list.
- Confirm the final cleanup conflict described under [round end](#round-end) before presenting a definitive mixed-edition answer when the tray matters. Also verify seven-player Flock timing if a variant changes the usual odd-turn rounds. Do not extrapolate the printed round numbers to a changed cube schedule.
- Distinguish published corrections from changes introduced by optional components. Record edition, page, mode and affected rule when resolving future discrepancies. Portal statistics, rivalry rankings and application implementation decisions are outside this document.
