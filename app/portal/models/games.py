from django.db import models
from django.db.models.functions import Cast

from .players import NPC, Player


class Game(models.Model):
    class HumanPlayerMode(models.TextChoices):
        SINGLE = "single_human", "Solo Game"
        MULTIPLE = "multi_human", "Competitive Game"

    date_played = models.DateField()

    human_player_mode = models.CharField(
        max_length=20,
        choices=HumanPlayerMode.choices,
    )

    class Meta:
        ordering = ["-date_played", "-id"]

    def __str__(self):
        return (
            f"Game {self.id} - "
            f"{self.date_played} - "
            f"{self.get_human_player_mode_display()}"
        )


class GameResult(models.Model):
    game = models.ForeignKey(
        Game,
        on_delete=models.CASCADE,
        related_name="results",
    )

    player = models.ForeignKey(
        Player,
        on_delete=models.PROTECT,
        related_name="game_results",
        null=True,
        blank=True,
    )

    npc = models.ForeignKey(
        NPC,
        on_delete=models.PROTECT,
        related_name="game_results",
        null=True,
        blank=True,
    )

    turn_order = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
    )

    score = models.PositiveSmallIntegerField()

    bird_points = models.PositiveSmallIntegerField(null=True, blank=True)
    bonus_card_points = models.PositiveSmallIntegerField(null=True, blank=True)
    end_of_round_goal_points = models.PositiveSmallIntegerField(null=True, blank=True)
    egg_points = models.PositiveSmallIntegerField(null=True, blank=True)
    cached_food_points = models.PositiveSmallIntegerField(null=True, blank=True)
    tucked_card_points = models.PositiveSmallIntegerField(null=True, blank=True)
    nectar_points = models.PositiveSmallIntegerField(null=True, blank=True)

    is_confirmed = models.BooleanField(
        default=False,
    )

    class Meta:
        ordering = ["game", "-score", "player"]

        constraints = [
            models.UniqueConstraint(
                fields=["game", "player"],
                name="unique_player_per_game",
            ),

            models.UniqueConstraint(
                fields=["game", "turn_order"],
                name="unique_turn_order_per_game",
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(
                        player__isnull=False,
                        npc__isnull=True,
                    )
                    |
                    models.Q(
                        player__isnull=True,
                        npc__isnull=False,
                    )
                ),
                name="game_result_exactly_one_participant",
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(
                        bird_points__isnull=True,
                        bonus_card_points__isnull=True,
                        end_of_round_goal_points__isnull=True,
                        egg_points__isnull=True,
                        cached_food_points__isnull=True,
                        tucked_card_points__isnull=True,
                        nectar_points__isnull=True,
                    )
                    | models.Q(
                        bird_points__isnull=False,
                        bonus_card_points__isnull=False,
                        end_of_round_goal_points__isnull=False,
                        egg_points__isnull=False,
                        cached_food_points__isnull=False,
                        tucked_card_points__isnull=False,
                        nectar_points__isnull=False,
                        score=(
                            Cast(models.F("bird_points"), models.IntegerField())
                            + models.F("bonus_card_points")
                            + models.F("end_of_round_goal_points")
                            + models.F("egg_points")
                            + models.F("cached_food_points")
                            + models.F("tucked_card_points")
                            + models.F("nectar_points")
                        ),
                    )
                ),
                name="game_result_valid_score_breakdown",
            ),
        ]

    @property
    def is_human(self):
        return self.player_id is not None

    @property
    def is_npc(self):
        return self.npc_id is not None

    @property
    def participant(self):
        if self.is_human:
            return self.player

        return self.npc

    def __str__(self):
        return (
            f"{self.game} - "
            f"{self.participant} - "
            f"({self.score})"
        )
