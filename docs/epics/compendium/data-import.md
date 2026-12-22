# Bird Compendium Data Import

The planned Django command `python manage.py import_compendium` loads the complete dataset from `data/compendium/`. Initial population and later refreshes use the same process. The JSON files are authoritative. Make lasting corrections there.

**A successful run replaces every row in all 14 Compendium tables.** Records omitted from the dataset and edits made only in Django admin are lost. The schema, indexes, constraints, and unrelated application data remain intact.

## Command and services

`app/portal/management/commands/import_compendium.py` resolves the dataset directory from `settings.BASE_DIR.parent`, calls the service, and reports results or raises `CommandError`. The command has one full-refresh mode. No dry run, manifest, or version table is required.

Keep the import services in `app/portal/services/compendium/`.

| Module | Responsibility |
|---|---|
| `compendium_loader.py` | Discover files, read UTF-8 JSON, and validate the complete dataset. |
| `compendium_importer.py` | Coordinate loading, clearing, transaction boundaries, import order, and record counts. |
| `reference_importer.py` | Create the seven reference tables’ records and map JSON codes to new model instances. |
| `bird_importer.py` | Create birds, habitat links, power category links, and payment options. |
| `card_importer.py` | Create bonus cards, hummingbird cards, and round goals. |

## Validate before deletion

Read the seven [reference files](database-design.md#reference-data), discover `birds/*.json`, and load `bonus_cards.json`, `hummingbird_cards.json`, and `round_goals.json`. Check for one bird file per declared set using the exact case of its code. Reject missing, empty, malformed, or mismatched files before clearing any rows.

Validate the [dataset format](database-design.md#data-preparation-and-maintenance), including required fields, types, nullability, unique codes, and reference resolution. Each bird needs at least one habitat and one valid payment option. Reject duplicate links or equivalent payment options after filling omitted quantities with zero. Preserve `[{}]` for free birds. Use the curated classifications and payment options directly.

## Refresh in one transaction

Use the Django ORM inside a single `transaction.atomic()` block.

1. Delete `BirdCard`, `BonusCard`, `HummingbirdCard`, and `RoundGoal` rows. Deleting birds cascades to `BirdCardHabitat`, `BirdCardPowerCategory`, and `PayableCost`.
2. Clear the seven reference tables once their protected dependents are gone.
3. Create reference records and build a lookup by code for each reference type.
4. Create birds and their related rows using the new database identities. Then create bonus cards, hummingbird cards, and round goals.
5. Commit only after every table is populated successfully. Let any failure roll back the entire refresh.

## Reporting and verification

Report errors with the source file and record code or position when available. Exit with a failure status on errors. After commit, report the number of records loaded per table and the overall total. Calculate counts from the import so the command accommodates future expansions.

Verify that a second run produces identical content and relationships without duplicates. Database IDs may change. Confirm that invalid input leaves existing records untouched and that a failure after deletion restores the previous data.

Revisit this strategy before linking game results or other external records to Compendium rows. Keep the command limited to validation during development until the full transaction can rebuild all 14 tables.
