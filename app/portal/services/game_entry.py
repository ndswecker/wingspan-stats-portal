from django.db import transaction
from django.core.exceptions import ValidationError

from ..models import NPC, Game, GameResult, Player

from .friendship import get_friends_for_player

from .achievements.snapshot import GameAchievementSnapshot

from .achievements.orchestrator import (
    synchronize_game_achievements,
)

class GameEntryError(Exception):
    """Raised when a game entry operation violates a business rule."""

@transaction.atomic
def create_game(
    *,
    game_data, 
    result_forms,
    acting_player: Player,
):

    _validate_result_participants(
        result_forms=result_forms,
        acting_player=acting_player,
    )

    game = Game.objects.create(
        date_played=game_data["date_played"],
        human_player_mode=game_data["human_player_mode"],
    )

    for form in result_forms:
        result_data = form.cleaned_data

        if result_data.get("DELETE"):
            continue

        if not result_data.get("is_populated"):
            continue

        result_player = result_data["player"]
        is_confirmed = False
        if result_player == acting_player:
            is_confirmed = True

        GameResult.objects.create(
            game=game,
            player=result_player,
            score=result_data["score"],
            turn_order=result_data["turn_order"],
            is_confirmed=is_confirmed
        )

    synchronize_game_achievements(
        game=game, 
        previous_state=None
    )

    return game

@transaction.atomic
def update_game(
    *,
    game: Game,
    game_data: dict,
    result_forms,
    acting_player: Player,
):
    """
    Update an existing game and its associated results.

    The caller is responsible for validating the GameForm and
    GameResultEditFormSet before calling this service.

    Confirmation state is determined by who performed each result change.
    """

    previous_state = GameAchievementSnapshot.from_game(
        game=game,
    )
    
    # Snapshot the existing GameResult records before making any changes.
    existing_results = {
        result.pk: result
        for result in GameResult.objects.select_for_update().filter(
            game=game,
        )
    }

    # Update the Game itself.
    game.date_played = game_data["date_played"]
    game.human_player_mode = game_data["human_player_mode"]

    game.save(
        update_fields=[
            "date_played",
            "human_player_mode",
        ]
    )

    forms_to_create = []
    forms_to_update = []

    # First determine which existing results must be deleted,
    # which results are being reassigned to another player,
    # and which rows are ordinary updates.
    for form in result_forms:
        delete_requested = form.cleaned_data.get(
            "DELETE",
            False,
        )

        existing_result_id = form.instance.pk

        # This is an existing GameResult.
        if existing_result_id:
            original_result = existing_results[
                existing_result_id
            ]

            if delete_requested:
                original_result.delete()
                continue

            submitted_player = form.cleaned_data["player"]

            player_changed = (
                submitted_player.pk
                != original_result.player_id
            )

            if player_changed:
                # Changing the player assignment is treated as removing
                # the old GameResult and creating a new GameResult for
                # the newly selected player.
                original_result.delete()
                forms_to_create.append(form)
                continue

            forms_to_update.append(form)
            continue

        # This is one of the extra ModelForm rows.
        if delete_requested:
            continue

        # Completely unused extra rows should not create GameResults.
        if not form.has_changed():
            continue

        forms_to_create.append(form)

    # Temporarily clear turn order for surviving existing results.
    #
    # This prevents transient uniqueness violations when two players swap
    # turn orders. For example, changing 1 -> 2 and 2 -> 1 cannot safely
    # be performed one row at a time while both old values still exist.
    GameResult.objects.filter(
        game=game,
    ).update(
        turn_order=None,
    )

    # Update existing GameResults whose player assignment did not change.
    for form in forms_to_update:
        original_result = existing_results[
            form.instance.pk
        ]

        result_data = form.cleaned_data

        submitted_score = result_data["score"]
        submitted_turn_order = result_data["turn_order"]

        score_changed = (
            submitted_score
            != original_result.score
        )

        acting_player_owns_result = (
            acting_player.pk == original_result.player_id
        )

        is_confirmed = original_result.is_confirmed

        if score_changed:
            # An owner changing their own score confirms it.
            # Anyone else changing the score invalidates confirmation.
            if acting_player_owns_result:
                is_confirmed = True
            else:
                is_confirmed = False

        else:
            # Later, when confirm_score is added to the edit form,
            # an owner may explicitly confirm an unchanged score.
            confirm_score = result_data.get(
                "confirm_score",
                False,
            )

            if (
                acting_player_owns_result
                and confirm_score
            ):
                is_confirmed = True

        original_result.score = submitted_score
        original_result.turn_order = submitted_turn_order
        original_result.is_confirmed = is_confirmed

        original_result.save(
            update_fields=[
                "score",
                "turn_order",
                "is_confirmed",
            ]
        )

    # Create genuinely new results as well as player reassignments.
    #
    # A reassignment is deliberately treated as:
    #
    # old result deleted
    # +
    # new result created
    #
    # Therefore the new owner starts unconfirmed unless they are the
    # player currently performing the edit.
    for form in forms_to_create:
        result_data = form.cleaned_data

        result_player = result_data["player"]

        is_confirmed = (
            acting_player.pk == result_player.pk
        )

        GameResult.objects.create(
            game=game,
            player=result_player,
            score=result_data["score"],
            turn_order=result_data["turn_order"],
            is_confirmed=is_confirmed,
        )

    synchronize_game_achievements(
        game=game,
        previous_state=previous_state
    )

@transaction.atomic
def delete_game(
    *,
    game: Game,
):
    """
    Delete a game and all its associated results.

    Event-based awards linked to deleted GameResults
    are removed through cascading deletion.

    The achievement orchestrator handles reevaluation
    of other affected achievements.
    """

    # Capture the game's state before deletion.
    previous_state = GameAchievementSnapshot.from_game(
        game=game,
    )

    # Delete the game, its results, and associated event awards.
    game.delete()

    # Reevaluate achievements affected by the deleted game.
    synchronize_game_achievements(
        game=None,
        previous_state=previous_state,
    )


def get_allowed_result_players(
    *,
    acting_player: Player,
):
    """Return active Players the acting Player may enter game results for.
    The acting Player may enter results for themselves and any of their friends."""

    friends = get_friends_for_player(
        player=acting_player,
    )

    allowed_player_ids = {
        friend.pk
        for friend in friends
    }

    allowed_player_ids.add(acting_player.pk)

    return (
        Player.objects
        .filter(
            pk__in=allowed_player_ids,
            is_active=True,
        )
        .order_by("name")
    )


def _validate_result_participants(
    *,
    result_forms,
    acting_player: Player,
) -> None:
    """
    Validate that all populated results reference an
    eligible human Player or NPC.

    Raises GameEntryError if a participant is invalid
    or the acting Player is not authorized to enter
    their result.
    """

    allowed_players, allowed_npcs = (
        get_allowed_result_participants(
            acting_player=acting_player,
        )
    )

    allowed_player_ids = set(
        allowed_players.values_list(
            "pk",
            flat=True,
        )
    )

    allowed_npc_ids = set(
        allowed_npcs.values_list(
            "pk",
            flat=True,
        )
    )

    for result_form in result_forms:
        result_data = result_form.cleaned_data

        if result_data.get("DELETE"):
            continue

        if not result_data.get("is_populated"):
            continue

        player = result_data.get("player")
        npc = result_data.get("npc")

        if (player is None) == (npc is None):
            raise GameEntryError(
                "Each result must reference exactly one "
                "human or computer player."
            )

        if player is not None:
            if player.pk not in allowed_player_ids:
                raise GameEntryError(
                    "You can only enter game results "
                    "for yourself or your friends."
                )

        if npc is not None:
            if npc.pk not in allowed_npc_ids:
                raise GameEntryError(
                    "Invalid computer player selection."
                )


def get_allowed_result_participants(
    *,
    acting_player: Player,
):
    players = get_allowed_result_players(
        acting_player=acting_player,
    )

    npcs = NPC.objects.all()

    return players, npcs


def validate_game_result_structure(
    *,
    human_player_mode,
    players,
    turn_orders,
    npcs=(),
):
    """
    Validate the participant composition and turn orders
    of a Wingspan game.

    Human Players may appear only once per game.
    NPCs may appear multiple times.
    """

    human_count = len(players)
    npc_count = len(npcs)
    participant_count = human_count + npc_count

    if participant_count > 5:
        raise ValidationError(
            "A game may have a maximum of five players, "
            "including computer players."
        )

    if (
        human_player_mode == Game.HumanPlayerMode.SINGLE
        and human_count != 1
    ):
        raise ValidationError(
            "A solo game must have exactly one human player."
        )

    if (
        human_player_mode == Game.HumanPlayerMode.MULTIPLE
        and human_count < 2
    ):
        raise ValidationError(
            "A competitive game must have two or more human players."
        )

    if len(players) != len(set(players)):
        raise ValidationError(
            "Each human player may appear only once."
        )

    if len(turn_orders) != len(set(turn_orders)):
        raise ValidationError(
            "Each provided turn order must be unique."
        )