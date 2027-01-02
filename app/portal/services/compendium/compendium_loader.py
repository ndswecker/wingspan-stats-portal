"""Load and validate the complete Compendium dataset without database access."""

import json
import re
from dataclasses import dataclass
from pathlib import Path


class CompendiumValidationError(ValueError):
    """Invalid or incomplete Compendium input."""


@dataclass
class CompendiumDataset:
    references: dict[str, list[dict]]
    bird_cards: list[dict]
    bonus_cards: list[dict]
    hummingbird_cards: list[dict]
    round_goals: list[dict]


REFERENCE_FIELDS = {"code": str, "name": str, "description": str | None}
REFERENCE_SCHEMAS = {
    "card_sets": {**REFERENCE_FIELDS, "release_year": int | None},
    "power_colors": {**REFERENCE_FIELDS, "activation_timing": str},
    "nest_types": REFERENCE_FIELDS,
    "habitats": REFERENCE_FIELDS,
    "geographic_regions": REFERENCE_FIELDS,
    "power_categories": REFERENCE_FIELDS,
    "hummingbird_groups": REFERENCE_FIELDS,
    "hummingbird_benefits": REFERENCE_FIELDS,
}

EXTERNAL_REFERENCE_FIELDS = {
    "ebird_species_code": str | None,
    "macaulay_asset_id": str | None,
    "photographer": str | None,
}

BIRD_FIELDS = {
    **EXTERNAL_REFERENCE_FIELDS,
    "code": str,
    "common_name": str,
    "scientific_name": str,
    "card_set": str,
    "power_color": str,
    "power_text": str,
    "is_predator": bool,
    "is_flocking": bool,
    "has_bonus_card_power": bool,
    "nest_type": str | None,
    "egg_capacity": int,
    "victory_points": int,
    "wingspan_cm": int | None,
    "beak_left": bool,
    "beak_right": bool,
    "flavor_text": str,
    "food_cost": int,
    "habitats": list,
    "geographic_regions": list,
    "power_categories": list,
    "payable_costs": list,
}

CARD_SCHEMAS = {
    "bonus_cards": {
        "code": str, "name": str, "card_set": str, "is_automa": bool,
        "condition": str, "scoring_text": str, "explanatory_text": str | None,
    },
    "hummingbird_cards": {
        **EXTERNAL_REFERENCE_FIELDS,
        "code": str, "common_name": str, "scientific_name": str,
        "hummingbird_group": str, "hummingbird_benefit": str,
        "beak_left": bool, "beak_right": bool,
    },
    "round_goals": {
        "code": str, "card_set": str, "title": str, "description": str,
    },
}

MAX_LENGTHS = {
    "ebird_species_code": 30, "macaulay_asset_id": 30, "photographer": 255,
    "code": 150, "name": 100, "activation_timing": 100,
    "common_name": 150, "scientific_name": 150, "title": 255,
}
REFERENCE_TARGETS = {
    "card_set": "card_sets",
    "power_color": "power_colors",
    "nest_type": "nest_types",
    "hummingbird_group": "hummingbird_groups",
    "hummingbird_benefit": "hummingbird_benefits",
}
PAYMENT_FIELDS = (
    "invertebrate", "seed", "fish", "fruit", "rodent", "nectar", "wild",
    "card_in_hand", "card_on_board",
)


def _unique_object(pairs):
    # The default JSON decoder silently discards earlier duplicate keys.
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _read_records(path):
    try:
        records = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    except (OSError, ValueError, RecursionError) as exc:
        raise CompendiumValidationError(f"{path}: {exc}") from exc

    if not isinstance(records, list) or not records:
        raise CompendiumValidationError(f"{path}: expected a nonempty JSON array")
    return records


def _validate_fields(record, schema):
    missing = schema.keys() - record.keys()
    extra = record.keys() - schema.keys()
    if missing:
        raise ValueError(f"missing fields: {', '.join(sorted(missing))}")
    if extra:
        raise ValueError(f"unexpected fields: {', '.join(sorted(extra))}")

    for field, expected in schema.items():
        value = record[field]
        # Python considers bool a subclass of int, but JSON distinguishes them.
        if not isinstance(value, expected) or (type(value) is bool and expected is not bool):
            raise ValueError(f"{field}: expected {expected}, got {type(value).__name__}")
        if isinstance(value, str):
            if not value.strip() and not (field == "power_text" and value == ""):
                raise ValueError(f"{field}: blank text")
            if "\x00" in value or re.search(r"[\ud800-\udfff]", value):
                raise ValueError(f"{field}: invalid database text")
            if field in MAX_LENGTHS and len(value) > MAX_LENGTHS[field]:
                raise ValueError(f"{field}: exceeds {MAX_LENGTHS[field]} characters")
        if type(value) is int and not 0 <= value <= 32767:
            raise ValueError(f"{field}: expected a nonnegative small integer")


def _validate_payments(bird):
    options = bird["payable_costs"]
    if not options:
        raise ValueError("payable_costs: expected at least one option")
    if bird["food_cost"] == 0 and options != [{}]:
        raise ValueError("payable_costs: a free bird requires [{}]")

    seen = set()
    for index, option in enumerate(options, start=1):
        label = f"payable_costs option {index}"
        if not isinstance(option, dict):
            raise ValueError(f"{label}: expected an object")
        if not option and bird["food_cost"] != 0:
            raise ValueError(f"{label}: empty payment requires zero food_cost")
        for resource, quantity in option.items():
            if resource not in PAYMENT_FIELDS:
                raise ValueError(f"{label}: unknown resource {resource!r}")
            if type(quantity) is not int or not 1 <= quantity <= 32767:
                raise ValueError(f"{label}: {resource} must be a positive small integer")
        quantities = tuple(option.get(key, 0) for key in PAYMENT_FIELDS)
        if quantities in seen:
            raise ValueError(f"{label}: duplicate payment option")
        seen.add(quantities)


def _validate_bird(bird, set_code, references):
    if bird["card_set"] != set_code:
        raise ValueError(f"card_set must match filename {set_code!r}")
    if not bird["habitats"]:
        raise ValueError("habitats: expected at least one habitat")
    if not bird["geographic_regions"]:
        raise ValueError("geographic_regions: expected at least one geographic region")
    if not bird["power_text"] and (bird["power_color"] != "white" or bird["power_categories"]):
        raise ValueError("blank power_text requires white power_color and empty power_categories")
    for field in ("habitats", "geographic_regions", "power_categories"):
        seen = set()
        for code in bird[field]:
            if not isinstance(code, str) or code not in references[field]:
                raise ValueError(f"{field}: unknown reference {code!r}")
            if code in seen:
                raise ValueError(f"{field}: duplicate reference {code!r}")
            seen.add(code)
    _validate_payments(bird)


def _validate_reference(record, name, seen_names):
    if name == "card_sets":
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}", record["code"]):
            raise ValueError("invalid card set code")
        return

    if name == "geographic_regions":
        code = record["code"]
        if len(code) > 50 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", code):
            raise ValueError("expected a lowercase kebab-case region code of at most 50 characters")
    elif not re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)*", record["code"]):
        raise ValueError("expected a lowercase snake_case reference code")
    if record["name"] in seen_names:
        raise ValueError(f"duplicate reference name {record['name']!r}")
    seen_names.add(record["name"])


def _validate_external_references(record):
    species = record["ebird_species_code"]
    asset = record["macaulay_asset_id"]
    if species is not None and not re.fullmatch(r"[a-z0-9]+", species):
        raise ValueError("ebird_species_code: expected lowercase ASCII letters and digits")
    if asset is not None and not re.fullmatch(r"[0-9]+", asset):
        raise ValueError("macaulay_asset_id: expected ASCII digits")
    if (asset is None) != (record["photographer"] is None):
        raise ValueError("macaulay_asset_id and photographer must both be populated or both null")


def _validate_card(record, references):
    if "ebird_species_code" in record:
        _validate_external_references(record)
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", record["code"]):
        raise ValueError("expected a lowercase kebab-case code")
    for field, target in REFERENCE_TARGETS.items():
        value = record.get(field)
        if value is not None and value not in references[target]:
            raise ValueError(f"{field}: unknown reference {value!r}")


def _load_records(path, schema, seen_codes, *, references=None, bird_set=None):
    records = _read_records(path)
    names = set()
    for index, record in enumerate(records, start=1):
        location = f"{path}, record {index}"
        if not isinstance(record, dict):
            raise CompendiumValidationError(f"{location}: expected an object")
        code = record.get("code")
        if isinstance(code, str):
            location += f" ({code!r})"
        try:
            _validate_fields(record, schema)
            if code in seen_codes:
                raise ValueError(f"duplicate code {code!r}")
            seen_codes.add(code)

            if references is None:
                _validate_reference(record, path.stem, names)
            else:
                _validate_card(record, references)
                if bird_set is not None:
                    _validate_bird(record, bird_set, references)
        except ValueError as exc:
            raise CompendiumValidationError(f"{location}: {exc}") from exc
    return records


def load_compendium(data_directory: Path) -> CompendiumDataset:
    """Return validated JSON records, retaining sparse payments and reference codes."""
    references = {}
    codes = {}
    for name, schema in REFERENCE_SCHEMAS.items():
        codes[name] = set()
        path = data_directory / "reference" / f"{name}.json"
        references[name] = _load_records(path, schema, codes[name])

    bird_directory = data_directory / "birds"
    expected = {f"{code}.json" for code in codes["card_sets"]}
    try:
        files = sorted(p for p in bird_directory.iterdir() if p.suffix.lower() == ".json")
    except OSError as exc:
        raise CompendiumValidationError(f"{bird_directory}: {exc}") from exc
    actual = {path.name for path in files}
    if expected != actual:
        raise CompendiumValidationError(
            f"{bird_directory}: missing files {sorted(expected - actual)}, "
            f"unexpected files {sorted(actual - expected)}"
        )

    birds = []
    bird_codes = set()
    for path in files:
        birds.extend(_load_records(
            path, BIRD_FIELDS, bird_codes, references=codes, bird_set=path.stem,
        ))

    cards = {}
    for name, schema in CARD_SCHEMAS.items():
        path = data_directory / f"{name}.json"
        cards[name] = _load_records(path, schema, set(), references=codes)
    return CompendiumDataset(references=references, bird_cards=birds, **cards)
