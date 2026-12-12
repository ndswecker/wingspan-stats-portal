from ...models import Game, GameResult
from .event import EventAchievement


class The180Club(EventAchievement):
    code = "the_180_club"
    name = "The 180 Club"
    description = "Score at least 180 points in a single game."

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:
        qualifying_results = []

        for result in game.results.filter(
            player__isnull=False,
        ):
            if result.score >= 180:
                qualifying_results.append(result)

        return qualifying_results


class TheDodo(EventAchievement):
    code = "the_dodo"
    name = "The Dodo"
    description = "Score fewer than 80 points in a single game."

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:
        qualifying_results = []

        for result in game.results.filter(
            player__isnull=False,
        ):
            if result.score < 80:
                qualifying_results.append(result)

        return qualifying_results


class TheShrike(EventAchievement):
    code = "the_shrike"
    name = "The Shrike"
    description = "Win a competitive game by at least 30 points and leave your competition impaled on a thorn. "

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:

        if game.human_player_mode != Game.HumanPlayerMode.MULTIPLE:
            return []

        results = sorted(
            game.results.filter(
                player__isnull=False,
            ),
            key=lambda result: result.score,
            reverse=True,
        )

        if len(results) < 2:
            return []

        winning_result = results[0]
        second_place_result = results[1]

        winning_margin = (
            winning_result.score - second_place_result.score
        )

        if 30 <= winning_margin < 40:
            return [winning_result]

        return []


class TheCassowary(EventAchievement):
    code = "the_cassowary"
    name = "The Rampaging Cassowary"
    description = "Disembowel your opponent in a competitive game by at least 40 points. This is your jungle."

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:

        if game.human_player_mode != Game.HumanPlayerMode.MULTIPLE:
            return []

        results = sorted(
            game.results.filter(
                player__isnull=False,
            ),
            key=lambda result: result.score,
            reverse=True,
        )

        if len(results) < 2:
            return []

        winning_result = results[0]
        second_place_result = results[1]

        winning_margin = (
            winning_result.score - second_place_result.score
        )

        if 40 <= winning_margin < 50:
            return [winning_result]

        return []


class Eviscerated(EventAchievement):
    code = "eviscerated_tourist"
    name = "Eviscerated Tourist"
    description = "Lose by at least 40 points in a competitive game and find yourself eviscerated by the rampaging Cassowary."

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:

        if game.human_player_mode != Game.HumanPlayerMode.MULTIPLE:
            return []

        results = list(
            game.results.filter(
                player__isnull=False,
            )
        )

        if len(results) < 2:
            return []

        winning_score = max(
            result.score for result in results
        )

        qualifying_results = []

        for result in results:
            score_difference = winning_score - result.score

            if 40 <= score_difference < 50:
                qualifying_results.append(result)

        return qualifying_results


class TheImpaledShrew(EventAchievement):
    code = "the_impaled_shrew"
    name = "The Impaled Shrew"
    description = "Lose by at least 30 points in a competitive game and find yourself impaled on a thorn by the merciless Shrike."

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:

        if game.human_player_mode != Game.HumanPlayerMode.MULTIPLE:
            return []

        results = list(
            game.results.filter(
                player__isnull=False,
            )
        )

        if len(results) < 2:
            return []

        winning_score = max(
            result.score for result in results
        )

        qualifying_results = []

        for result in results:
            score_difference = winning_score - result.score

            if 30 <= score_difference < 40:
                qualifying_results.append(result)

        return qualifying_results


class TheRavenousPeregrine(EventAchievement):
    code = "the_peregrine"
    name = "The Ravenous Peregrine"
    description = "Decapitate your opponent in a competitive game by at least 50 or more points. All coward beneath your shadow."

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:

        if game.human_player_mode != Game.HumanPlayerMode.MULTIPLE:
            return []

        results = sorted(
            game.results.filter(
                player__isnull=False,
            ),
            key=lambda result: result.score,
            reverse=True,
        )

        if len(results) < 2:
            return []

        winning_result = results[0]
        second_place_result = results[1]

        winning_margin = (
            winning_result.score - second_place_result.score
        )

        if 50 <= winning_margin:
            return [winning_result]

        return []


class TheDecapitatedDunlin(EventAchievement):
    code = "the_decapitated_dunlin"
    name = "The Decapitated Dunlin"
    description = "Lose by 50 or more points in a competitive game and find yourself decapitated by the ravenous Peregrine. How can you live with yourself?"

    @classmethod
    def evaluate(cls, *, game: Game) -> list[GameResult]:

        if game.human_player_mode != Game.HumanPlayerMode.MULTIPLE:
            return []

        results = list(
            game.results.filter(
                player__isnull=False,
            )
        )

        if len(results) < 2:
            return []

        winning_score = max(
            result.score for result in results
        )

        qualifying_results = []

        for result in results:
            score_difference = winning_score - result.score

            if 50 <= score_difference:
                qualifying_results.append(result)

        return qualifying_results