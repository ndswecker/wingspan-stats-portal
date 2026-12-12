# Wingspan Portal — Dynamic Game Player Entry

**Status:** Implemented

**Scope:** Game creation workflow

## 1. Objective

Add Game lets an authenticated user with a linked Player record enter a completed Wingspan game. The page starts with one result row. Users can add or remove rows for human and computer players before saving.

Django forms and formsets handle validation. Server-rendered templates and HTMX handle dynamic rows without custom JavaScript.

## 2. Participant Entry

- Each row contains Player, Score, and optional Turn Order.
- The Player picker lists the acting player and their friends who are active, along with all NPCs in the catalog. The acting player must also be active to appear in the picker.
- **Add Another Player** adds a row. **Remove** removes a row when more than one is displayed.
- A game can have up to five seats, including humans and NPCs.
- A human can appear once per game. The same NPC can be selected for multiple seats.

### Game Modes

- **Solo Game** requires exactly one human player.
- **Competitive Game** requires at least two human players.

The selected mode must agree with the human count. NPCs count toward the five-seat limit in either mode.

### Validation and Confirmation

Every populated row needs a valid participant and a nonnegative integer score. A score of zero is valid. Turn order is optional. Provided turn orders must be integers from 1 through 5 and unique across all seats. The server validates the game and results before saving.

The acting player's own result and all NPC results are saved as confirmed. Results entered for friends stay pending until each friend confirms their own result.

## 3. Request Flow

1. `GameCreateView` renders the date and mode fields and a `GameResultFormSet` with one empty row.
2. When a user adds or removes a row, HTMX posts the current form values to `game_result_rows`. Django adjusts the formset management data and reindexes rows after a removal. It returns just the result-row partial, preserving the remaining selections, scores, and turn orders. The date and mode fields stay in place outside the swapped section. These requests leave the database untouched.
3. On final submission, the view validates `GameForm` and `GameResultFormSet`. Each populated row resolves its typed participant choice (`player:<id>` or `npc:<id>`) to the corresponding model. The formset excludes blank and deleted rows from lineup validation.
4. On a valid submission, `create_game()` rechecks participant eligibility, saves the game and results atomically, and synchronizes achievements. The view redirects to Edit Game. Invalid submissions redisplay the bound forms and validation errors.

## 4. Data Model

A `Game` stores the date and human player mode. Each `GameResult` stores a game reference, score, optional turn order, and confirmation state. Migration `0012` added the `NPC` model and the NPC reference on `GameResult`. A database constraint requires exactly one participant reference per result, either `Player` or `NPC`. Existing human results retain their `Player` references.

## 5. Files and Responsibilities

| File | Responsibility |
|---|---|
| [forms.py](../../app/portal/forms.py) | Participant choices, row validation, and formset validation |
| [views/games.py](../../app/portal/views/games.py) | Add Game requests, HTMX row updates, and final submission |
| [game_entry.py](../../app/portal/services/game_entry.py) | Participant eligibility, lineup rules, atomic persistence, and confirmation |
| [game_create.html](../../app/portal/templates/portal/game_create.html) | Add Game page and form |
| [game_result_rows.html](../../app/portal/templates/portal/game_result_rows.html) | Result rows, row controls, management fields, and errors |
| [urls.py](../../app/portal/urls.py) | Add Game and result-row routes |
| [models.py](../../app/portal/models.py) | Game, result, and participant models and constraints |

The separate Edit Game workflow is covered in [Game Management](game-management.md).

## 6. Verification Cases

- Start with one row. Add and remove rows after entering participant selections, scores, and turn orders. The remaining values, date, and game mode should be preserved.
- Save a solo game with one human and NPCs, and a competitive game with two humans and NPCs. Both should accept up to five total seats.
- Select the same NPC twice with different scores and turn orders. Both results should be saved and confirmed.
- Check that a missing score, duplicate human, duplicate turn order, or lineup inconsistent with the selected mode produces a validation error.
- Verify that a result for an eligible friend is pending and the acting player's own result is confirmed.
