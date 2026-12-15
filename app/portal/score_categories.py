from dataclasses import dataclass


@dataclass(frozen=True)
class ScoreCategory:
    label: str
    field_name: str


SCORE_CATEGORIES = {
    "birds": ScoreCategory("Birds", "bird_points"),
    "bonus_cards": ScoreCategory("Bonus cards", "bonus_card_points"),
    "end_of_round_goals": ScoreCategory("End-of-round goals", "end_of_round_goal_points"),
    "eggs": ScoreCategory("Eggs", "egg_points"),
    "cached_food": ScoreCategory("Cached Food", "cached_food_points"),
    "tucked_cards": ScoreCategory("Tucked cards", "tucked_card_points"),
    "nectar": ScoreCategory("Nectar", "nectar_points"),
}
