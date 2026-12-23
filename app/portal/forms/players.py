from django import forms

from ..models import Game, Player
from ..services.player_access import get_viewable_players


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
