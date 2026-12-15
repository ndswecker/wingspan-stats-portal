from django.db import transaction
from django.core.exceptions import ValidationError

from ..models import NPC, Game, GameResult, Player
from ..score_categories import SCORE_CATEGORIES

from .friendship import get_friends_for_player

from .achievements.snapshot import GameAchievementSnapshot

from .achievements.orchestrator import (
    synchronize_game_achievements,
)

class GameEntryError(Exception):
    """Raised when a game entry operation violates a business rule."""


def _get_category_scores(result_data):
    return {
        category.field_name: result_data.get(category.field_name)
        for category in SCORE_CATEGORIES.values()
    }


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
        result_npc = result_data["npc"]

        is_confirmed = (
            result_npc is not None
            or result_player == acting_player
        )

        GameResult.objects.create(
            game=game,
            player=result_player,
            npc=result_npc,
            score=result_data["score"],
            turn_order=result_data["turn_order"],
            is_confirmed=is_confirmed,
            **_get_category_scores(result_data),
        )

    synchronize_game_achievements(
        game=game,
        previous_state=None,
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
    Update an existing game and its associated participant results.

    The caller is responsible for validating the GameForm and
    GameResultEditFormSet before calling this service.

    Existing results retain their identity unless their participant
    assignment changes. Participant reassignments are treated as
    deleting the original result and creating a replacement.

    Human result confirmation is determined by who performed
    each result change. NPC results are automatically confirmed.
    """

    # Reload and lock the Game to capture its original database state
    # before applying any submitted changes.
    game = Game.objects.select_for_update().get(
        pk=game.pk,
    )

    previous_state = GameAchievementSnapshot.from_game(
        game=game,
    )

    # Capture and lock the existing GameResult records.
    existing_results = {
        result.pk: result
        for result in GameResult.objects.select_for_update(
            of=("self",)
        ).filter(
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

    # Determine which results must be deleted, which participants
    # are being reassigned, and which results require ordinary updates.
    for form in result_forms:
        result_data = form.cleaned_data

        delete_requested = result_data.get(
            "DELETE",
            False,
        )

        existing_result_id = form.instance.pk

        # Process an existing GameResult.
        if existing_result_id is not None:
            original_result = existing_results.get(
                existing_result_id
            )

            if original_result is None:
                raise GameEntryError(
                    "The selected result does not belong to this game "
                    "or no longer exists."
                )

            if delete_requested:
                original_result.delete()
                continue

            submitted_player = result_data["player"]
            submitted_npc = result_data["npc"]

            submitted_player_id = (
                submitted_player.pk
                if submitted_player is not None
                else None
            )

            submitted_npc_id = (
                submitted_npc.pk
                if submitted_npc is not None
                else None
            )

            participant_changed = (
                submitted_player_id != original_result.player_id
                or submitted_npc_id != original_result.npc_id
            )

            if participant_changed:
                # Remove the original result and create a replacement
                # for the newly selected participant.
                original_result.delete()
                forms_to_create.append(form)
                continue

            forms_to_update.append(form)
            continue

        # Process a new GameResult form.
        if delete_requested:
            continue

        # Ignore completely unused extra forms.
        if not result_data.get("is_populated"):
            continue

        forms_to_create.append(form)

    # Temporarily clear turn orders for surviving existing results.
    #
    # This prevents transient uniqueness violations when participants
    # exchange turn orders.
    GameResult.objects.filter(
        game=game,
    ).update(
        turn_order=None,
    )

    # Update existing results whose participant assignment
    # has not changed.
    for form in forms_to_update:
        original_result = existing_results[
            form.instance.pk
        ]

        result_data = form.cleaned_data

        submitted_score = result_data["score"]
        submitted_turn_order = result_data["turn_order"]

        score_changed = (
            submitted_score != original_result.score
        )

        acting_player_owns_result = (
            acting_player.pk == original_result.player_id
        )

        is_confirmed = original_result.is_confirmed

        if original_result.is_npc:
            # NPC results are always automatically confirmed.
            is_confirmed = True

        elif score_changed:
            # An owner changing their own score confirms it.
            # Anyone else changing the score invalidates confirmation.
            is_confirmed = acting_player_owns_result

        else:
            # Allow the owner to explicitly confirm an unchanged score.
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
        category_scores = _get_category_scores(result_data)
        for field_name, points in category_scores.items():
            setattr(original_result, field_name, points)

        original_result.save(
            update_fields=[
                "score",
                "turn_order",
                "is_confirmed",
                *category_scores,
            ]
        )

    # Create new results and replacements for reassigned participants.
    #
    # NPC results are automatically confirmed. Human results are
    # confirmed only when they belong to the acting Player.
    for form in forms_to_create:
        result_data = form.cleaned_data

        result_player = result_data["player"]
        result_npc = result_data["npc"]

        is_confirmed = (
            result_npc is not None
            or result_player == acting_player
        )

        GameResult.objects.create(
            game=game,
            player=result_player,
            npc=result_npc,
            score=result_data["score"],
            turn_order=result_data["turn_order"],
            is_confirmed=is_confirmed,
            **_get_category_scores(result_data),
        )

    # Reconcile achievements affected by the game's modification.
    synchronize_game_achievements(
        game=game,
        previous_state=previous_state,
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
