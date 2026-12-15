from django.db import migrations, models
from django.db.models.functions import Cast


class Migration(migrations.Migration):
    dependencies = [
        ("portal", "0012_npc_alter_gameresult_player_gameresult_npc_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="gameresult",
            name="bird_points",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="gameresult",
            name="bonus_card_points",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="gameresult",
            name="end_of_round_goal_points",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="gameresult",
            name="egg_points",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="gameresult",
            name="cached_food_points",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="gameresult",
            name="tucked_card_points",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="gameresult",
            name="nectar_points",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.AddConstraint(
            model_name="gameresult",
            constraint=models.CheckConstraint(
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
        ),
    ]
