from django import forms

from ..models import BirdCard


class BirdSearchForm(forms.Form):
    bird = forms.ModelChoiceField(
        queryset=BirdCard.objects.all(),
        to_field_name="code",
        required=True,
        widget=forms.HiddenInput(),
        error_messages={
            "required": "Select a bird from the suggestions.",
            "invalid_choice": "Please select a valid bird.",
        },
    )
