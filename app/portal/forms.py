import secrets

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.forms import (
    BaseFormSet, 
    BaseModelFormSet,
    formset_factory,
    modelformset_factory,
)
from django.utils import timezone
from django.db import models

from .models import (
    Game, 
    GameResult, 
    Player, 
    handle_validator,
    NPC,
)
from .score_categories import SCORE_CATEGORIES

from .services.game_entry import (
    get_allowed_result_players,
    get_allowed_result_participants,
    validate_game_result_structure,
)

from .services.feathered_foe import FeatheredFoeWinnerMethod

from .services.player_access import get_viewable_players

User = get_user_model()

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

class PlayerStatisticsFilterForm(forms.Form):
    player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        empty_label="Select a player",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    game_type = forms.ChoiceField(
        choices=Game.HumanPlayerMode.choices,
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    def __init__(
        self,
        *args,
        user=None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        if user is None:
            self.fields["player"].queryset = Player.objects.none()
            return

        viewable_players = get_viewable_players(
            user=user,
        )

        self.fields["player"].queryset = viewable_players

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
                "End date must be on or after the start date.",
            )

        return cleaned_data

class PlayerScoreTrendsFilterForm(forms.Form):

    player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        empty_label="Select a Player",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    secondary_player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        required=False,
        empty_label = "No Comparison",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    game_type = forms.ChoiceField(
        choices=Game.HumanPlayerMode.choices,
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    def __init__(
        self, 
        *args, 
        user=None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        if user is None:
            self.fields["player"].queryset = Player.objects.none()
            self.fields["secondary_player"].queryset = Player.objects.none()
        else:
            viewable_players = get_viewable_players(
                user=user,
            )

            self.fields["player"].queryset = viewable_players
            self.fields["secondary_player"].queryset = viewable_players


    def clean(self):
        cleaned_data = super().clean()

        player = cleaned_data.get("player")
        secondary_player = cleaned_data.get("secondary_player")
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if (
            player is not None
            and secondary_player is not None
            and player == secondary_player
        ):
            self.add_error(
                "secondary_player",
                "The comparison player must be different from the primary player.",
            )

        if (
            start_date and end_date and start_date > end_date
        ):
            self.add_error(
                "end_date",
                "End date cannot be earlier than start date.",
            )

        return cleaned_data

class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
            }
        ),
    )

    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
            }
        ),
    )

    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
            }
        ),
    )

    invite_code = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
            }
        ),
    )

    existing_player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        required=False,
        empty_label="Select an existing player",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    new_player_name = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
            }
        ),
    )

    new_player_handle = forms.CharField(
        max_length=32,
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
            }
        ),
    )

    class Meta(UserCreationForm.Meta):
        model = User

        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "password1",
            "password2",
            "invite_code",
            "existing_player",
            "new_player_name",
            "new_player_handle"
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["existing_player"].queryset = (
            Player.objects
            .filter(user__isnull=True)
            .order_by("name")
        )

        self.fields["username"].widget.attrs.update(
            {
                "class": "form-control",
            }
        )

        self.fields["password1"].widget.attrs.update(
            {
                "class": "form-control",
            }
        )

        self.fields["password2"].widget.attrs.update(
            {
                "class": "form-control",
            }
        )

    def clean_invite_code(self):
        invite_code = self.cleaned_data["invite_code"]

        if not secrets.compare_digest(
            invite_code,
            settings.REGISTRATION_INVITE_CODE,
        ):
            raise ValidationError(
                "Invalid invitation code."
            )

        return invite_code

    def clean_new_player_name(self):
        new_player_name = self.cleaned_data["new_player_name"].strip()

        if (
            new_player_name
            and Player.objects.filter(name=new_player_name).exists()
        ):
            raise ValidationError(
                "A player with this name already exists. "
                "Select the existing player instead."
            )

        return new_player_name

    def clean_new_player_handle(self):
        new_player_handle = self.cleaned_data["new_player_handle"].strip()

        if not new_player_handle:
            return new_player_handle

        handle_validator(new_player_handle)

        if Player.objects.filter(
            handle=new_player_handle,
        ).exists():
            raise ValidationError("This handle is already in use.")

        return new_player_handle


    def clean(self):
        cleaned_data = super().clean()

        existing_player = cleaned_data.get("existing_player")
        new_player_name = cleaned_data.get("new_player_name")
        new_player_handle = cleaned_data.get("new_player_handle")

        if existing_player and (new_player_name or new_player_handle):
            raise ValidationError(
                "Select an existing player or enter a new player name "
                "and handle, not both."
            )

        if existing_player is None and not new_player_name:
            self.add_error(
                "new_player_name",
                "Enter a name for the new player.",
            )

        if existing_player is None and not new_player_handle:
            self.add_error(
                "new_player_handle",
                "Enter a handle for the new player",
            )

        return cleaned_data


class PlayerGameHistoryFilterForm(forms.Form):
    player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        empty_label="Select a Player",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    secondary_player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        required=False,
        empty_label="No Comparison",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    def __init__(
        self, 
        *args, 
        user=None,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        if user is None:
            self.fields["player"].queryset = Player.objects.none()
            self.fields["secondary_player"].queryset = Player.objects.none()
            return

        viewable_players = get_viewable_players(
            user=user,
        )

        self.fields["player"].queryset = viewable_players
        self.fields["secondary_player"].queryset = viewable_players

    def clean(self):
        cleaned_data = super().clean()

        player = cleaned_data.get("player")
        secondary_player = cleaned_data.get("secondary_player")
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if (
            player is not None
            and secondary_player is not None
            and player == secondary_player
        ):
            self.add_error(
                "secondary_player",
                "The comparison player must be different from the primary player.",
            )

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


# ---------------------------------------------------------------------------
# Feathered Foe Forms
# ---------------------------------------------------------------------------

class FeatheredFoeForm(forms.Form):
    primary_player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        empty_label="Select a Player",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        )
    )

    secondary_player = forms.ModelChoiceField(
        queryset=Player.objects.none(),
        empty_label="Select a Player",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    winner_method = forms.ChoiceField(
        choices=[
            (FeatheredFoeWinnerMethod.STANDARD, "Standard — Game Wins"),
            (FeatheredFoeWinnerMethod.ALTERNATIVE, "Alternative — Night Wins"),
        ],
        initial=FeatheredFoeWinnerMethod.STANDARD,
        required=False,
        widget=forms.RadioSelect(
            attrs={
                "class": "form-check-input",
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

        if acting_player is None:
            self.fields["primary_player"].queryset = Player.objects.none()
            self.fields["secondary_player"].queryset = Player.objects.none()

            return 

        allowed_players = get_allowed_result_players(
            acting_player=acting_player,
        )

        self.fields["primary_player"].queryset = allowed_players
        self.fields["secondary_player"].queryset = allowed_players

    def clean_winner_method(self):
        return (
            self.cleaned_data["winner_method"]
            or FeatheredFoeWinnerMethod.STANDARD
        )

    def clean(self):
        cleaned_data = super().clean()

        primary_player = cleaned_data.get("primary_player")
        secondary_player = cleaned_data.get("secondary_player")
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if (
            primary_player is not None
            and secondary_player is not None
            and primary_player == secondary_player
        ):
            self.add_error(
                "secondary_player",
                "The secondary player must be different from the primary player."
            )

        if (
            start_date is not None
            and end_date is not None
            and end_date < start_date
        ):
            self.add_error(
                "end_date",
                "The end date cannot be earlier than the start date."
            )

        return cleaned_data

class TurnOrderResearchFilterForm(forms.Form):
    """
    Select two players and an optional date range
    for turn-order research.
    """

    principal_player = forms.ModelChoiceField(
        queryset=Player.objects.all(),
        empty_label="Select Principal Player",
        label="Principal Player",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    opponent_player = forms.ModelChoiceField(
        queryset=Player.objects.all(),
        empty_label="Select Opponent",
        label="Opponent Player",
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
                "type": "date",
                "class": "form-control",
            }
        ),
    )

    end_date = forms.DateField(
        required=False,
        label="End Date",
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "form-control",
            }
        ),
    )

    def clean(self):
        """
        Validate player selections and date boundaries.
        """

        cleaned_data = super().clean()

        # 1. Retrieve the validated form values.
        principal_player = cleaned_data.get("principal_player")
        opponent_player = cleaned_data.get("opponent_player")
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        # 2. Ensure the players are different.
        if (
            principal_player is not None
            and opponent_player is not None
            and principal_player == opponent_player
        ):
            self.add_error(
                "opponent_player",
                "The opponent must be different from the principal player.",
            )

        # 3. Ensure the date range is valid.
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

class PlayerPrivacyForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = ["is_public"]

        widgets = {
            "is_public": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            )
        }


class HomeLeaderboardFilterForm(forms.Form):
    """
    Filter controls for the Home page leaderboards.

    Both Community and Friends leaderboards share
    the same period, ranking metric, and game type.
    """

    PERIOD_CHOICES = [
        ("30", "Last 30 Days"),
        ("90", "Last 90 Days"),
        ("all", "All Time"),
    ]

    RANKING_CHOICES = [
        ("average_score", "Average Score"),
        ("games_played", "Games Played"),
    ]

    GAME_TYPE_CHOICES = [
        ("all", "All Games"),
        *Game.HumanPlayerMode.choices,
    ]

    period = forms.ChoiceField(
        choices=PERIOD_CHOICES,
        initial="30",
        required=True,
        label="Time Period",
        widget=forms.Select(
            attrs={"class": "form-select"},
        ),
    )

    ranking_metric = forms.ChoiceField(
        choices=RANKING_CHOICES,
        initial="average_score",
        required=True,
        label="Rank By",
        widget=forms.Select(
            attrs={"class": "form-select"},
        ),
    )

    game_type = forms.ChoiceField(
        choices=GAME_TYPE_CHOICES,
        initial="all",
        required=True,
        label="Game Type",
        widget=forms.Select(
            attrs={"class": "form-select"},
        ),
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
