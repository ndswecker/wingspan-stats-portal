from .event_achievements import (
    The180Club,
    TheDodo,
    TheShrike,
    TheImpaledShrew,
    TheCassowary,
    Eviscerated,
    TheRavenousPeregrine,
    TheDecapitatedDunlin
)

from .monthly_achievements import (
    BackyardBirderSolo,
    BackyardBirderCompetitive,
    HardcoreListerSolo,
    HardcoreListerCompetitive,
)


EVENT_ACHIEVEMENTS = (
    The180Club,
    TheDodo,
    TheShrike,
    TheImpaledShrew,
    TheCassowary,
    Eviscerated,
    TheRavenousPeregrine,
    TheDecapitatedDunlin
)


MONTHLY_ACHIEVEMENTS = (
    BackyardBirderSolo,
    BackyardBirderCompetitive,
    HardcoreListerSolo,
    HardcoreListerCompetitive,
)


ALL_ACHIEVEMENTS = (
    *EVENT_ACHIEVEMENTS,
    *MONTHLY_ACHIEVEMENTS,
)