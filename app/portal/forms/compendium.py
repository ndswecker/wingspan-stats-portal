from django import forms
from django.core.paginator import InvalidPage, Paginator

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


class BirdCollectionForm(forms.Form):
    """Validate the ordered collection before loading any full cards."""

    codes = forms.Field(widget=forms.MultipleHiddenInput)
    page = forms.IntegerField(min_value=1)
    page_size = 12

    def clean_codes(self):
        codes = self.cleaned_data["codes"]
        limit = BirdCard.objects.filter(card_set__code="core").count()
        if len(codes) > limit:
            raise forms.ValidationError("This collection exceeds the Base Game size.")
        code_field = forms.SlugField(max_length=150, strip=False)
        for code in codes:
            code_field.clean(code)
        if len(set(codes)) != len(codes):
            raise forms.ValidationError("Each bird may appear only once.")
        if BirdCard.objects.filter(code__in=codes).count() != len(codes):
            raise forms.ValidationError("The catalog has changed. Refresh Browse Birds.")
        return codes

    def clean(self):
        cleaned = super().clean()
        if "codes" in cleaned and "page" in cleaned:
            paginator = Paginator(cleaned["codes"], self.page_size)
            try:
                cleaned["collection_page"] = paginator.page(cleaned["page"])
            except InvalidPage:
                self.add_error("page", "Choose a page in this collection.")
        return cleaned
