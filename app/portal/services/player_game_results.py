from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from django.db.models import Exists, OuterRef, QuerySet
from django.db import transaction
from django.core.exceptions import PermissionDenied

from ..models import Game, Player, GameResult


class GameOutcome(StrEnum):
    WIN = "win"
    LOSS = "loss"
    TIE = "tie"


@dataclass(frozen=True)
class PlayerGameResult:
    game: Game
    player: Player
    score: int
    outcome: GameOutcome


@dataclass(frozen=True)
class PlayerDailyResult:
    player: Player
    date_played: date
    game_results: list[PlayerGameResult]
    games_played: int
    wins: int
    losses: int
    ties: int
    total_score: int


@dataclass(frozen=True)
class PlayerHistorySummary:
    player: Player
    games_played: int
    wins: int
    losses: int
    ties: int
    total_score: int


@dataclass(frozen=True)
class PlayerHistory:
    daily_results: list[PlayerDailyResult]
    summary: PlayerHistorySummary


def select_player_competitive_games(
    *,
    player: Player,
    start_date: date | None = None,
    end_date: date | None = None,
    fully_confirmed_only: bool = False,
) -> QuerySet[Game]:
    """
    Select competitive games involving a player within an optional date range.

    Optionally restrict results to fully confirmed games.
    """
    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):
        raise ValueError(
            "start_date cannot be later than end_date."
        )

    games = (
        Game.objects
        .filter(
            human_player_mode=Game.HumanPlayerMode.MULTIPLE,
            results__player=player,
        )
    )

    if fully_confirmed_only:
        # A game is eligible only when every participant's result
        # has been confirmed.
        unconfirmed_results = GameResult.objects.filter(
            game_id=OuterRef("pk"),
            is_confirmed=False,
        )

        games = (
            games
            .alias(
                has_unconfirmed_results=Exists(unconfirmed_results),
            )
            .filter(
                has_unconfirmed_results=False,
            )
        )

    if start_date is not None:
        games = games.filter(
            date_played__gte=start_date,
        )

    if end_date is not None:
        games = games.filter(
            date_played__lte=end_date,
        )

    return (
        games
        .prefetch_related("results__player")
        .order_by("-date_played", "-id")
    )


def select_player_games(
    *,
    player: Player,
    game_type: str = "all",
    start_date: date | None = None,
    end_date: date | None = None,
) -> QuerySet[Game]:
    """
    Select all games in which a player participated.

    Includes confirmed and unconfirmed games.
    Prefetches all game results and their participants.
    Optional date bounds are inclusive.
    """
    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):
        raise ValueError(
            "start_date cannot be later than end_date."
        )

    valid_game_types = {
        "all",
        *Game.HumanPlayerMode.values,
    }

    if game_type not in valid_game_types:
        raise ValueError("Invalid game type.")

    games = (
        Game.objects
        .filter(results__player=player)
        .prefetch_related(
            "results__player",
            "results__npc",
        )
    )

    if game_type != "all":
        games = games.filter(
            human_player_mode=game_type,
        )

    if start_date is not None:
        games = games.filter(
            date_played__gte=start_date,
        )

    if end_date is not None:
        games = games.filter(
            date_played__lte=end_date,
        )

    return games.order_by(
        "-date_played",
        "-id",
    )


def build_my_game_rows(
    *,
    games,
    acting_player: Player,
) -> list[dict]:
    """
    Prepare a player's games for display in the My Games table.

    Assumes games have their results and players prefetched.
    Performs no database queries when used with select_player_games().
    """
    game_rows = []

    for game in games:
        results = list(game.results.all())

        acting_result = next(
            (
                result
                for result in results
                if result.player_id == acting_player.pk
            ),
            None,
        )

        if acting_result is None:
            raise ValueError(
                f"Game {game.pk} does not contain the acting player."
            )

        game_rows.append(
            {
                "id": game.pk,
                "date_played": game.date_played,
                "game_type": game.get_human_player_mode_display(),
                "my_score": acting_result.score,
                "players": ", ".join(
                    result.participant.name
                    for result in results
                ),
                "my_confirmed": acting_result.is_confirmed,
                "fully_confirmed": all(
                    result.is_confirmed
                    for result in results
                ),
                "is_competitive": (game.human_player_mode == Game.HumanPlayerMode.MULTIPLE)
            }
        )

    return game_rows


def calculate_player_game_result(
    *,
    game: Game,
    player: Player,
) -> PlayerGameResult:
    """
    Calculate the selected player's outcome for one competitive game.

    Competitive outcomes are determined exclusively by human
    Player scores. NPC results are excluded from evaluation.
    """

    if game.human_player_mode != Game.HumanPlayerMode.MULTIPLE:
        raise ValueError(
            "Player game results can only be calculated for competitive games."
        )

    game_results = [
        result
        for result in game.results.all()
        if result.is_human
    ]

    player_result = None

    for result in game_results:
        if result.player_id == player.id:
            player_result = result
            break

    if player_result is None:
        raise ValueError(
            "The selected player did not participate in this game."
        )

    highest_score = max(
        result.score
        for result in game_results
    )

    if player_result.score < highest_score:
        outcome = GameOutcome.LOSS

    else:
        highest_score_count = sum(
            1
            for result in game_results
            if result.score == highest_score
        )

        if highest_score_count > 1:
            outcome = GameOutcome.TIE
        else:
            outcome = GameOutcome.WIN

    return PlayerGameResult(
        game=game,
        player=player,
        score=player_result.score,
        outcome=outcome,
    )


def build_player_game_results(
    *,
    games: QuerySet[Game],
    player: Player,
) -> list[PlayerGameResult]:
    """
    Build the selected player's result for each competitive game.
    """
    player_game_results = []

    for game in games:
        player_game_result = calculate_player_game_result(
            game=game,
            player=player,
        )

        player_game_results.append(
            player_game_result,
        )

    return player_game_results


def group_player_game_results_by_date(
    *,
    player_game_results: list[PlayerGameResult],
) -> dict[date, list[PlayerGameResult]]:
    """
    Group a player's calculated game results by the date each game was played.
    """
    results_by_date = defaultdict(list)

    for player_game_result in player_game_results:
        date_played = (
            player_game_result.game.date_played
        )

        results_by_date[date_played].append(
            player_game_result,
        )

    return dict(results_by_date)


def calculate_player_daily_result(
    *,
    player: Player,
    date_played: date,
    player_game_results: list[PlayerGameResult],
) -> PlayerDailyResult:
    """
    Calculate one player's aggregate competitive results for one date.
    """
    wins = 0
    losses = 0
    ties = 0
    total_score = 0

    for player_game_result in player_game_results:
        if player_game_result.player != player:
            raise ValueError(
                "All game results must belong to the selected player."
            )

        if (
            player_game_result.game.date_played
            != date_played
        ):
            raise ValueError(
                "All game results must belong to the selected date."
            )

        total_score += (
            player_game_result.score
        )

        if (
            player_game_result.outcome
            == GameOutcome.WIN
        ):
            wins += 1

        elif (
            player_game_result.outcome
            == GameOutcome.LOSS
        ):
            losses += 1

        elif (
            player_game_result.outcome
            == GameOutcome.TIE
        ):
            ties += 1

    return PlayerDailyResult(
        player=player,
        date_played=date_played,
        game_results=player_game_results,
        games_played=len(player_game_results),
        wins=wins,
        losses=losses,
        ties=ties,
        total_score=total_score,
    )


def build_player_daily_results(
    *,
    player: Player,
    grouped_player_game_results: dict[
        date,
        list[PlayerGameResult],
    ],
) -> list[PlayerDailyResult]:
    """
    Build the player's daily results from game results grouped by date.
    """
    player_daily_results = []

    for (
        date_played,
        player_game_results,
    ) in grouped_player_game_results.items():
        player_daily_result = (
            calculate_player_daily_result(
                player=player,
                date_played=date_played,
                player_game_results=player_game_results,
            )
        )

        player_daily_results.append(
            player_daily_result,
        )

    player_daily_results.sort(
        key=lambda daily_result: (
            daily_result.date_played
        ),
        reverse=True,
    )

    return player_daily_results


def calculate_player_history_summary(
    *,
    player: Player,
    player_daily_results: list[PlayerDailyResult],
) -> PlayerHistorySummary:
    """
    Calculate aggregate totals for a player's rendered game history.
    """
    games_played = 0
    wins = 0
    losses = 0
    ties = 0
    total_score = 0

    for daily_result in player_daily_results:
        if daily_result.player != player:
            raise ValueError(
                "All daily results must belong to the selected player."
            )

        games_played += (
            daily_result.games_played
        )
        wins += (
            daily_result.wins
        )
        losses += (
            daily_result.losses
        )
        ties += (
            daily_result.ties
        )
        total_score += (
            daily_result.total_score
        )

    return PlayerHistorySummary(
        player=player,
        games_played=games_played,
        wins=wins,
        losses=losses,
        ties=ties,
        total_score=total_score,
    )


def build_player_history(
    *,
    player: Player,
    start_date: date | None = None,
    end_date: date | None = None,
    fully_confirmed_only: bool = False,
) -> list[PlayerDailyResult]:
    """
    Build a player's competitive game history grouped into daily results.
    """

    # Select all competitive games involving the player
    # within the requested date range.
    games = select_player_competitive_games(
        player=player,
        start_date=start_date,
        end_date=end_date,
        fully_confirmed_only=fully_confirmed_only,
    )

    # Convert each selected game into a PlayerGameResult.
    # This is where the player's WIN, LOSS, or TIE
    # outcome is determined.
    player_game_results = (
        build_player_game_results(
            games=games,
            player=player,
        )
    )

    # Organize the individual game results by
    # the date each game was played.
    grouped_player_game_results = (
        group_player_game_results_by_date(
            player_game_results=player_game_results,
        )
    )

    # Build one PlayerDailyResult for each date,
    # including daily totals and individual games.
    player_daily_results = (
        build_player_daily_results(
            player=player,
            grouped_player_game_results=grouped_player_game_results,
        )
    )

    return player_daily_results


def build_player_history_with_summary(
    *,
    player: Player,
    start_date: date | None = None,
    end_date: date | None = None,
    fully_confirmed_only: bool = False,
) -> PlayerHistory:
    """
    Build a player's competitive history together with aggregate totals.
    """

    # Build the detailed daily history first.
    player_daily_results = build_player_history(
        player=player,
        start_date=start_date,
        end_date=end_date,
        fully_confirmed_only=fully_confirmed_only
    )

    # Roll the daily results into totals for the
    # complete rendered date range.
    summary = calculate_player_history_summary(
        player=player,
        player_daily_results=player_daily_results,
    )

    return PlayerHistory(
        daily_results=player_daily_results,
        summary=summary,
    )

def select_pending_game_results(
    *,
    player: Player,
):
    pending_game_results = (
        GameResult.objects.filter(
            player=player,
            is_confirmed=False,
        )
        .select_related(
            "game",
            "player",
        )
        .order_by(
            "-game__date_played",
            "-game_id",
        )
    )

    return pending_game_results

@transaction.atomic
def confirm_game_result(
    *,
    game_result: GameResult,
    acting_player: Player,
):
    if game_result.player_id != acting_player.pk:
        raise PermissionDenied

    game_result.is_confirmed = True

    game_result.save(
        update_fields=[
            "is_confirmed",
        ]
    )