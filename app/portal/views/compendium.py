from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from ..forms import BirdCollectionForm, BirdSearchForm
from ..models import BirdCard
from ..presentation.compendium import build_bird_card_presentation
from ..services.compendium.bird_lookup import (
    get_bird_card,
    get_bird_cards,
    get_bird_filter_options,
    get_bird_search_options,
)
from ..services.compendium.rules import RULE_EDITIONS, render_rulebook


def compendium_home(request):
    """Display the public Compendium landing page."""
    return render(request, "portal/compendium/home.html")


def compendium_rules(request, edition, mode=None):
    """Display one complete public rulebook."""
    if mode == "standard" and edition in RULE_EDITIONS:
        return redirect("portal:compendium-rules", edition=edition)

    mode = mode or "standard"
    rulebook = render_rulebook(edition, mode)
    if rulebook is None:
        raise Http404("Rulebook not found.")

    edition_name = edition.title()
    if len(RULE_EDITIONS[edition]) > 1:
        edition_name += f" · {mode.title()}"
    context = {
        "rulebook": rulebook,
        "editions": RULE_EDITIONS,
        "edition": edition,
        "mode": mode,
        "edition_name": edition_name,
    }
    return render(request, "portal/compendium/rules.html", context)


def bird_browse(request):
    """Supply the public mini-card catalog for client-side browsing."""
    context = {"catalog": get_bird_filter_options()}
    return render(request, "portal/compendium/bird_browse.html", context)


@require_POST
def bird_collection(request):
    """Render only the requested page of the browser's ordered selection."""
    form = BirdCollectionForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Invalid bird collection or page.")

    page = form.cleaned_data["collection_page"]
    try:
        birds = get_bird_cards(codes=page.object_list)
    except BirdCard.DoesNotExist:
        # The catalog can be refreshed between validation and retrieval.
        return HttpResponseBadRequest("The bird catalog has changed.")

    cards = [build_bird_card_presentation(bird) for bird in birds]
    context = {
        "page": page,
        "cards": cards,
        "has_photos": any(card.photograph for card in cards),
    }
    return render(request, "portal/compendium/_bird_collection.html", context)


def bird_search(request):
    """Display the search form or redirect to the selected bird's profile."""
    search_form = BirdSearchForm(request.GET if "bird" in request.GET else None)

    if search_form.is_bound and search_form.is_valid():
        bird = search_form.cleaned_data["bird"]
        return redirect("portal:bird-detail", code=bird.code)

    context = {
        "search_form": search_form,
        "bird_options": get_bird_search_options(),
    }
    return render(request, "portal/compendium/bird_search.html", context)


def bird_detail(request, code):
    """Display a bird profile with a fresh search form."""
    try:
        bird = get_bird_card(code=code)
    except BirdCard.DoesNotExist as exc:
        raise Http404("Bird not found.") from exc

    context = {
        "bird": bird,
        "card": build_bird_card_presentation(bird),
        "search_form": BirdSearchForm(),
        "bird_options": get_bird_search_options(),
    }
    return render(request, "portal/compendium/bird_detail.html", context)
