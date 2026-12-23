from django import forms
from django.core.exceptions import ValidationError
from django.forms import (
    BaseFormSet,
    BaseModelFormSet,
    formset_factory,
    modelformset_factory,
)
from django.utils import timezone

from ..models import Game, GameResult, NPC
from ..score_categories import SCORE_CATEGORIES
from ..services.game_entry import (
    get_allowed_result_participants,
    get_allowed_result_players,
    validate_game_result_structure,
)


def build_participant_choices(
    *,
    acting_player,
):
    """
    Build selectable game participant choices from eligible
    human Players and available NPCs.
    """

    players, npcs = get_allowed_result_participants(
        acting_player=acting_player,
    )

    choices = [
        ("", "Select a Player"),
    ]

    choices.extend(
        (f"player:{player.pk}", player.name)
        for player in players
    )

    choices.extend(
        (f"npc:{npc.pk}", npc.name)
        for npc in npcs
    )

    return choices

class GameForm(forms.ModelForm):
    class Meta:
        model = Game
        fields = [
            "date_played",
            "human_player_mode"
        ]
        widgets = {
            "date_played": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date",
                }
            ),
            "human_player_mode": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if not self.is_bound:
            self.fields["date_played"].initial = timezone.localdate()

    def clean_date_played(self):
        date_played = self.cleaned_data["date_played"]

        if date_played > timezone.localdate():
            raise ValidationError("The date played cannot be in the future")

        return date_played


class ScoreBreakdownFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for category in SCORE_CATEGORIES.values():
            self.fields[category.field_name] = forms.IntegerField(
                label=category.label,
                required=False,
                min_value=0,
                max_value=32767,
                widget=forms.TextInput(
                    attrs={
                        "class": "form-control",
                        "inputmode": "numeric",
                        "data-score-category": "",
                    },
                ),
            )

    @property
    def score_breakdown_fields(self):
        return tuple(
            self[category.field_name] for category in SCORE_CATEGORIES.values()
        )

    @property
    def has_score_breakdown_errors(self):
        return any(field.errors for field in self.score_breakdown_fields)

    def clean_score_breakdown(self, cleaned_data):
        fields = self.score_breakdown_fields
        has_entry = any(field.data not in field.field.empty_values for field in fields)
        if not has_entry:
            return False

        for field in fields:
            if field.name in cleaned_data and cleaned_data[field.name] is None:
                self.add_error(field.name, "Enter points for this category, including zero.")

        score = cleaned_data.get("score")
        if score is not None and not self.has_score_breakdown_errors:
            category_total = sum(cleaned_data[field.name] for field in fields)
            if category_total != score:
                self.add_error(
                    None,
                    ValidationError(
                        f"The breakdown adds up to {category_total}. The overall score is {score}.",
                        code="score_breakdown_mismatch",
                    ),
                )

        return True


class GameResultForm(ScoreBreakdownFormMixin, forms.Form):
    participant = forms.ChoiceField(
        label="Player",
        choices=[],
        required=False,
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    score = forms.IntegerField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "min": 0,
                "inputmode": "numeric",
            }
        ),
    )

    turn_order = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=5,
        widget=forms.NumberInput(
            attrs={
                "class": "form-control",
                "min": 1,
                "max": 5,
                "inputmode": "numeric",
            }
        ),
    )

    def __init__(
        self,
        *args,
        acting_player=None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        self.acting_player = acting_player

        if acting_player is None:
            self.fields["participant"].choices = [
                ("", "Select a Player"),
            ]
            return

        self.fields["participant"].choices = build_participant_choices(
            acting_player=acting_player,
        )

    def clean(self):
        cleaned_data = super().clean()

        participant = cleaned_data.get("participant")
        score = cleaned_data.get("score")
        turn_order = cleaned_data.get("turn_order")
        has_breakdown = self.clean_score_breakdown(cleaned_data)

        cleaned_data["player"] = None
        cleaned_data["npc"] = None

        row_is_blank = (
            not participant
            and score is None
            and turn_order is None
            and not has_breakdown
        )

        if row_is_blank:
            cleaned_data["is_populated"] = False
            return cleaned_data

        cleaned_data["is_populated"] = True

        if not participant:
            self.add_error(
                "participant",
                "Select a player for this result.",
            )

        if score is None:
            self.add_error(
                "score",
                "Enter a score for this player.",
            )

        if participant:
            participant_type, participant_id = participant.split(":", 1)

            if participant_type == "player":
                allowed_players = get_allowed_result_players(
                    acting_player=self.acting_player,
                )

                player = allowed_players.filter(
                    pk=participant_id,
                ).first()

                if player is None:
                    self.add_error(
                        "participant",
                        "Invalid player selection.",
                    )
                else:
                    cleaned_data["player"] = player

            elif participant_type == "npc":
                npc = NPC.objects.filter(
                    pk=participant_id,
                ).first()

                if npc is None:
                    self.add_error(
                        "participant",
                        "Invalid NPC selection.",
                    )
                else:
                    cleaned_data["npc"] = npc

        return cleaned_data

class BaseGameResultFormSet(BaseFormSet):
    def __init__(
        self,
        *args,
        human_player_mode=None,
        acting_player=None,
        **kwargs
    ):
        self.human_player_mode = human_player_mode
        self.acting_player = acting_player
        super().__init__(*args, **kwargs)

    def get_form_kwargs(self, index):
        kwargs = super().get_form_kwargs(index)

        kwargs["acting_player"] = self.acting_player

        return kwargs

    def clean(self):
        super().clean()

        if any(
            form.errors
            for form in self.forms
            if not self._should_delete_form(form)
        ):
            return

        players = []
        npcs = []
        turn_orders = []

        for form in self.forms:
            if form.cleaned_data.get("DELETE"):
                continue

            if not form.cleaned_data.get("is_populated"):
                continue

            player = form.cleaned_data["player"]
            npc = form.cleaned_data["npc"]
            turn_order = form.cleaned_data["turn_order"]

            if player is not None:
                players.append(player)

            if npc is not None:
                npcs.append(npc)

            if turn_order is not None:
                turn_orders.append(turn_order)

        validate_game_result_structure(
            human_player_mode=self.human_player_mode,
            players=players,
            npcs=npcs,
            turn_orders=turn_orders,
        )


GameResultFormSet = formset_factory(
    GameResultForm,
    formset=BaseGameResultFormSet,
    extra=1,
    max_num=5,
    validate_max=True,
    can_delete=True,
)

class GameResultEditForm(ScoreBreakdownFormMixin, forms.ModelForm):
    participant = forms.ChoiceField(
        label="Player",
        choices=[],
        required=True,
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    scorecard_participant = forms.CharField(
        required=False,
        widget=forms.HiddenInput(attrs={"data-scorecard-participant": ""}),
    )

    class Meta:
        model = GameResult

        fields = [
            "participant",
            "score",
            "turn_order",
            "scorecard_participant",
        ]

        widgets = {
            "score": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 0,
                }
            ),
            "turn_order": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                    "max": 5,
                    "inputmode": "numeric",
                }
            ),
        }

    def __init__(
        self,
        *args,
        acting_player=None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        self.acting_player = acting_player

        if acting_player is None:
            self.fields["participant"].choices = [
                ("", "Select a Player"),
            ]
        else:
            self.fields["participant"].choices = (
                build_participant_choices(
                    acting_player=acting_player,
                )
            )

        # Initialize the participant selection for
        # an existing GameResult.
        if self.instance.pk is not None:

            if self.instance.is_human:
                self.initial["participant"] = (
                    f"player:{self.instance.player_id}"
                )

            elif self.instance.is_npc:
                self.initial["participant"] = (
                    f"npc:{self.instance.npc_id}"
                )

            # The shared scorecard fields are validated together and saved by update_game.
            for field in self.score_breakdown_fields:
                self.initial[field.name] = getattr(self.instance, field.name)
            self.initial["scorecard_participant"] = self.initial.get("participant")

    def clean_turn_order(self):
        turn_order = self.cleaned_data["turn_order"]

        if turn_order is not None and not 1 <= turn_order <= 5:
            raise ValidationError(
                "Turn order must be between 1 and 5."
            )

        return turn_order

    def clean(self):
        cleaned_data = super().clean()

        participant = cleaned_data.get("participant")

        cleaned_data["player"] = None
        cleaned_data["npc"] = None
        cleaned_data["is_populated"] = False

        if not participant:
            return cleaned_data

        has_breakdown = self.clean_score_breakdown(cleaned_data)
        if has_breakdown and cleaned_data.get("scorecard_participant") != participant:
            self.add_error(
                None,
                "The selected participant changed. Remove the breakdown and enter it again for this participant.",
            )

        if (
            participant == self.initial.get("participant")
            and any(
                self.initial.get(field.name) is not None
                for field in self.score_breakdown_fields
            )
            and any(
                field.html_name not in self.data
                for field in self.score_breakdown_fields
            )
        ):
            self.add_error(
                None,
                "The saved breakdown fields are missing from this submission. Reload the page and try again.",
            )

        participant_type, participant_id = (
            participant.split(":", 1)
        )

        if participant_type == "player":
            allowed_players = get_allowed_result_players(
                acting_player=self.acting_player,
            )

            player = allowed_players.filter(
                pk=participant_id,
            ).first()

            if player is None:
                self.add_error(
                    "participant",
                    "Invalid player selection.",
                )
            else:
                cleaned_data["player"] = player

        elif participant_type == "npc":
            npc = NPC.objects.filter(
                pk=participant_id,
            ).first()

            if npc is None:
                self.add_error(
                    "participant",
                    "Invalid NPC selection.",
                )
            else:
                cleaned_data["npc"] = npc

        cleaned_data["is_populated"] = (
            cleaned_data["player"] is not None
            or cleaned_data["npc"] is not None
        )

        return cleaned_data


class BaseGameResultEditFormSet(BaseModelFormSet):
    def __init__(
        self,
        *args,
        human_player_mode=None,
        acting_player=None,
        **kwargs,
    ):
        self.human_player_mode = human_player_mode
        self.acting_player = acting_player

        super().__init__(*args, **kwargs)

    def get_form_kwargs(self, index):
        kwargs = super().get_form_kwargs(index)

        kwargs["acting_player"] = self.acting_player

        return kwargs

    def clean(self):
        super().clean()

        if any(self.errors):
            return

        players = []
        npcs = []
        turn_orders = []

        for form in self.forms:
            result_data = form.cleaned_data

            if result_data.get("DELETE"):
                continue

            if not result_data.get("is_populated"):
                continue

            player = result_data["player"]
            npc = result_data["npc"]
            turn_order = result_data["turn_order"]

            if player is not None:
                players.append(player)

            if npc is not None:
                npcs.append(npc)

            if turn_order is not None:
                turn_orders.append(turn_order)

        validate_game_result_structure(
            human_player_mode=self.human_player_mode,
            players=players,
            npcs=npcs,
            turn_orders=turn_orders,
        )


GameResultEditFormSet = modelformset_factory(
    GameResult,
    form=GameResultEditForm,
    formset=BaseGameResultEditFormSet,
    extra=0,
    max_num=5,
    validate_max=True,
    can_delete=True,
)


class MyGamesFilterForm(forms.Form):
    GAME_TYPE_CHOICES = [
        ("all", "All Games"),
        *Game.HumanPlayerMode.choices,
    ]

    game_type = forms.ChoiceField(
        choices=GAME_TYPE_CHOICES,
        initial="all",
        label="Game Type",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    start_date = forms.DateField(
        required=False,
        label="Start Date",
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    end_date = forms.DateField(
        required=False,
        label="End Date",
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if (
            start_date is not None
            and end_date is not None
            and start_date > end_date
        ):
            self.add_error(
                "end_date",
                "End date cannot be earlier than start date.",
            )

        return cleaned_data
