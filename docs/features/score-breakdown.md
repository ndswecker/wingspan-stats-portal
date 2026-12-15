# Optional Score Breakdowns

Status: Draft specification

## Purpose

Allow players to optionally record how each scoring category contributed to a game result. Preserve quick total-only game entry while enabling dedicated Wingspan players to understand their scoring strategies, how those strategies change, and how they compare with opponents.

The resulting data should also support future research into associations between scoring categories, total scores, and wins. This feature establishes reliable data capture; it does not require a comprehensive analytics suite at launch.

## Scope

- Add, view, edit, and remove a category breakdown for an individual player result.
- Support breakdowns for human and NPC participants whose points can be represented accurately by the seven categories. Keep total-only entry available for every participant.
- Keep total-only results fully supported, including historical results.
- Allow different participants in the same game to have different levels of recorded detail.
- Make recorded breakdowns usable for future analysis without inferring missing scores.

Out of scope for the initial feature: custom scoring categories, card-level scoring, individual round or habitat detail, automatic score extraction, strategy recommendations, and claims about causal effects on winning.

## User experience

When entering or editing a game, the user records an overall score for each participant. Keep Participant, Score, and optional Turn Order visible in each row. A **Score breakdown** button opens that participant’s scorecard dialog. The user can itemize one participant’s score and leave the other participants’ results total-only.

When a breakdown is complete, show its calculated total. If an existing manually entered total differs, explain the discrepancy and let the user correct the entries before saving; do not silently overwrite a conflicting total. A saved complete breakdown and its total must agree.

Users can add, correct, or remove a breakdown while creating a result or editing a historical result. Existing game view and manage permissions govern access to breakdowns.

### Game Detail chart

Game Detail shows a horizontal Plotly chart whenever a game has results. Each participant has a bar on the same points scale, in the same order as the Results table. The overall score appears at the end of each bar.

- An itemized result stacks its category points in registry order. Each category has a consistent color across participants and games, defined in `app/portal/services/chart_style.py`.
- A total-only result uses one neutral bar labeled **Overall score only**. The chart still appears when every result is total-only.
- A recorded zero takes up no width in the chart. The Results table lets users expand saved breakdowns to see all seven values, including zeros. It labels unitemized results **Overall score only**.

### Scorecard dialog

- Use the same dialog on Add Game and Edit Game. Identify the participant and show the category inputs, overall score, and running sum of the entered category values. Start a new breakdown with blank fields and prefill a saved breakdown on Edit Game.
- **Done** closes the dialog and keeps the entries in the participant row. Show whether a breakdown is present or incomplete on the row so the user can review the lineup before saving.
- **Remove breakdown** clears the itemization in the pending form and retains the overall score. The removal takes effect when the game is saved.
- Keep the scorecard fields inside the existing game form as part of the participant’s formset row. Opening and closing the dialog and updating the running sum happen in the browser. The existing game submission saves the game and its results together.

### Completeness policy

Validate completeness separately for each result:

- If every category field is empty, save the overall score and leave all category fields empty in storage.
- If any category contains an entry, including zero, require a valid integer in all seven category fields. Require the sum of those category scores to equal the overall score.
- If a category is missing or invalid, identify the participant and the category that needs attention. If the sum differs, show the entered total and the category sum. Preserve the entries so the user can correct them or explicitly remove the breakdown before saving.

Users can leave the section unfinished while editing. A saved result is either total-only or has a complete breakdown.

### Game submission and row changes

On final submission, Add Game and Edit Game use the same server-side breakdown validation for each active participant row. If any breakdown is invalid, reject the entire save and redisplay the submitted game and rows with their entered values. Flag each affected participant row where the error is visible with the dialog closed. Inside the scorecard, show the relevant field errors or both totals so the user can correct the entry.

Preserve entered category values, including blanks, zeros, and unfinished breakdowns, when the existing HTMX actions add or remove participant rows. On Add Game, category values follow surviving rows when the formset reindexes them. On Edit Game, preserve the identities and category values of surviving rows when a row is marked for deletion. Adding a row starts its scorecard blank. Row changes may occur while a scorecard is incomplete.

Keep existing participant reassignment and confirmation behavior. Reassigning a participant creates a replacement result that starts with a blank scorecard. Changes to the overall score follow the existing `is_confirmed` rules. Adding, changing, or removing a breakdown while keeping the overall score the same leaves confirmation unchanged.

## Scoring categories and meaning

Store points earned in each category, rather than underlying token counts or scoring inputs.

| Category | Registry key | `GameResult` field | Meaning |
|---|---|---|---|
| Birds | `birds` | `bird_points` | Points from played bird cards |
| Bonus cards | `bonus_cards` | `bonus_card_points` | Points earned from bonus card objectives |
| End-of-round goals | `end_of_round_goals` | `end_of_round_goal_points` | Combined points awarded for round goals |
| Eggs | `eggs` | `egg_points` | Points from eggs remaining at final scoring |
| Cached Food | `cached_food` | `cached_food_points` | Points awarded for food cached on birds at final scoring |
| Tucked cards | `tucked_cards` | `tucked_card_points` | Points from cards tucked beneath birds |
| Nectar | `nectar` | `nectar_points` | Points awarded through nectar scoring when applicable |

Effects that add eggs, cached food, or tucked cards contribute to their respective final scoring categories; do not count them again as a separate bird-power category.

Every scorecard shows all seven categories, regardless of the game’s rules or expansions. Enter zero for a category that earned no points or was unused under the game’s rules. For example, a complete breakdown for a game without Nectar scoring records Nectar as `0`. If a participant’s scoring cannot be represented accurately by these categories, the user can save that result as total-only.

## Data requirements

A breakdown belongs to exactly one existing player result, which already identifies the game and participant. A result has at most one current breakdown.

Preserve these two storage states:

| State | Meaning |
|---|---|
| Total-only | All seven category fields are `NULL` and the overall score is retained |
| Complete breakdown | All seven category fields contain integers. Zero means the category contributed no points, including when the game did not use that category |

Do not backfill historical category scores with zeros or reconstruct them from a total. Store category scores as whole numbers and validate the seven entries and their sum on submission. Avoid arbitrary upper limits based only on typical game scores.

The total remains available for every result, whether or not a breakdown exists. Persist changes so that a result cannot end up with a total that contradicts its complete breakdown. Removing a breakdown preserves the last valid total. Deleting a result must not leave orphaned breakdown data.

### Storage direction

Extend the existing `GameResult` model and its table with a dedicated nullable integer field for each supported scoring category, including Cached Food. Store a total-only result with all category fields set to `NULL`. Store a recorded zero as the integer `0`. Keep the overall score required on every result.

### Python category registry

Define the category metadata in a shared Python registry. Each entry contains the stable key, display label, and Django model field name listed above. The registry is the reference for category metadata, and `GameResult` stores the recorded points.

Forms and downstream services use the registry to look up categories. For example, `cached_food` resolves to `cached_food_points`, which a service can read on a result or use in a Django ORM query. Django maps the field name to the database column.

Use all seven registered categories for each breakdown. A recorded zero counts as an entered value.

## Future analysis enabled

The captured data should support these questions without requiring a new interpretation of category meanings:

| Question | Required records |
|---|---|
| Where do my points come from? | My complete breakdowns |
| How has my scoring mix changed over time? | My complete breakdowns and game dates |
| How does my scoring compare with opponents? | Complete, comparable breakdowns for those participants |
| How does my scoring differ between wins and losses? | My complete breakdowns and game outcomes |
| Which categories distinguish winners within a game? | Comparable breakdowns for winners and opponents in that game |

Support analysis of both absolute category points and each category’s share of the total. Define percentage behavior for a zero total. Keep total-only results out of category averages and include recorded zeros for the selected results. A report that distinguishes an unused category from zero points under applicable rules needs separate scoring rules data.

Reports must disclose coverage, such as “18 of 30 results have breakdowns,” and use only records appropriate to the comparison. Missing opponent breakdowns must not invalidate a player’s personal analysis. Use available game mode and participant context to compare like results.

Optional entry creates a self-selected sample. Future research views should describe associations in the recorded sample and avoid presenting category correlations as proof that a strategy causes wins.

## Acceptance criteria

1. A user can save a valid total-only result with the same required information as before. All category fields are stored as `NULL`.
2. Existing results remain valid and display no invented category values.
3. A user can save a complete breakdown for one participant while other participants retain totals only.
4. Entering any category value, including zero, requires a valid integer in all seven category fields. A blank or invalid category produces an error for that participant and category.
5. The category sum must equal the overall score on both create and edit. A mismatch identifies the participant and shows both totals so the user can correct the entry.
6. Every scorecard shows all seven categories, including Cached Food and Nectar. A complete breakdown for a game without Nectar scoring records Nectar as `0`.
7. On Add Game and Edit Game, a user can clear all category values and save the result with its overall score and all seven category fields set to `NULL`.
8. Game Detail shows one horizontal bar per participant, with an overall score label. Itemized bars use the consistent category palette and total-only bars use a single neutral color. Games with a mix of result types and games with only totals both show the chart. The Results table displays saved category points, including zeros, or labels the result **Overall score only**.
9. Breakdown access follows existing result permissions, and result deletion leaves no orphaned data.
10. The stored data can be queried by participant, game date, category, and outcome while distinguishing total-only results from recorded zeros.
11. Each category registry key resolves to its designated nullable integer field on `GameResult`.
12. Each participant row on Add Game and Edit Game opens its own scorecard. Edit Game loads saved values, and closing the dialog preserves current entries until final submission.
13. An invalid breakdown blocks the entire game save on both Add Game and Edit Game. The response preserves submitted values and identifies the affected participant and the error.
14. Adding a participant or removing an earlier row preserves the surviving participants’ breakdown values, including zeros and unfinished entries, on both Add Game and Edit Game.
15. Reassigning a participant starts a replacement result with a blank scorecard. Changes to the overall score follow existing confirmation rules, and category-only changes preserve the current confirmation state.

## Implementation planning

Plan a backward-compatible migration that adds the seven nullable fields to `GameResult` and leaves historical category values empty. Review game creation, editing, and other result write paths so that changing a total on an itemized result cannot create a contradiction or silently erase detail.

Verification should cover total-only compatibility, complete and incomplete input, sum mismatches, zeros for unused categories, mixed-detail participants, edits and removal, participant reassignment, confirmation, permissions, and deletion behavior. Verify the Game Detail chart with itemized, mixed, and total-only results, and check that recorded zeros remain visible in the Results table. Advanced research reporting can be specified separately.
