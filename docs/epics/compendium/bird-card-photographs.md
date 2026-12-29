# Bird Compendium — BirdCard photographs

*Draft for review. The application changes described here are pending.*

## Goal and scope

A visitor opening a [bird profile](bird-card-search.md) can see a hand-selected Macaulay Library photograph, identify the photographer and follow a link to the original asset. An independent link to the eBird species profile lets visitors explore the bird even when no photograph has been selected.

Curate one photograph at a time. The first release can ship with a single photograph. Every uncurated card retains its existing content and layout. The same curation and display rules apply to both card types.

| Model | Source under `data/compendium/` | Cards | Insert the three keys after |
|---|---|---:|---|
| `BirdCard` | `birds/*.json` | 707 | `card_set` |
| `HummingbirdCard` | `hummingbird_cards.json` | 40 | `scientific_name` |

Taxonomy reconciliation identified a code for each of the 747 cards. Photo selection proceeds independently. The [Amethyst Woodstar example](database-design.md#hummingbird-card-file) shows a hummingbird with its species code and no selected photograph.

## Curation workflow

1. Find a card by its permanent code or search the relevant JSON file for `"macaulay_asset_id": null`. Use the [curated eBird association](database-design.md#ebird-taxonomy-reconciliation) to find a representative bird. Preserve the printed names even when the eBird profile uses a different name.
2. Browse Macaulay Library photographs manually. Choose a clear view of the intended species that reads well at card width. Gallery rankings can help with discovery but never determine or replace the selection.
3. Open the individual asset page. Verify the photograph and copy its numeric asset ID and photographer's credited name, preserving spelling and accents. Record the eBird species code independently when known.
4. Edit the bird's existing JSON record and use the normal [Compendium refresh](data-import.md). Check the resulting profile, attribution and destination links.
5. To replace a photograph, update both the ID and credit together. To remove it, set both `macaulay_asset_id` and `photographer` to `null` and refresh. Keep the species code if it still applies. Remove or replace unavailable assets and withdraw photographs whose use is no longer permitted.

The curated card files remain the [source of truth](database-design.md). The refresh replaces the database rows, so database-only edits would be lost. There is no separate photo map, automated gallery search or requirement to process an entire card set at once.

## Card metadata (Option D)

Every card in both datasets requires three flat keys in order — `ebird_species_code`, `macaulay_asset_id` and `photographer`. Use JSON `null` for missing values. The species link and photograph are independent. Always fill or clear the asset ID and photographer together.

For example, the American Robin can link to eBird before a photo is selected. This excerpt shows its initial values.

```json
{
    "code": "american-robin",
    "card_set": "core",
    "ebird_species_code": "amerob",
    "macaulay_asset_id": null,
    "photographer": null
}
```

The selected Bald Eagle photograph illustrates a completed entry in [core.json](../../../data/compendium/birds/core.json). Both examples omit unrelated fields for brevity.

```json
{
    "code": "bald-eagle",
    "card_set": "core",
    "ebird_species_code": "baleag",
    "macaulay_asset_id": "516458921",
    "photographer": "Maxime Légaré-Vézina"
}
```

Keep only the identifiers and photographer credit in the card data. The [importer](data-import.md#external-references-for-both-card-types) converts explicit `null` values to empty strings in the corresponding [columns on each model](database-design.md#external-references). The presentation layer derives the links. No separate table, nested object, stored URL or local image file is required.

## Presentation and delivery

For standard cards, the [lookup service](../../../app/portal/services/compendium/bird_lookup.py) carries the stored values into `BirdCardData`. The [presentation layer](../../../app/portal/presentation/compendium/bird_card.py) builds an optional photograph and an independent eBird link. Construct HTTPS URLs centrally from the validated identifiers. The Bald Eagle illustrates the three distinct destinations.

| Purpose | Example |
|---|---|
| Browser image source | [480-pixel CDN image](https://cdn.download.ams.birds.cornell.edu/api/v2/asset/516458921/480) |
| Original photograph and credit | [Macaulay Library asset 516458921](https://macaulaylibrary.org/asset/516458921) |
| Species information | [Bald Eagle on eBird](https://ebird.org/species/baleag) |

For hummingbirds, use the same URL construction, attribution and fallback rules wherever the card is displayed. Preserve the hummingbird group, benefit and beak information. No new profile route is required by this specification.

On standard cards, place the optional photograph between the [BirdCard](../../../app/portal/templates/portal/compendium/_bird_card.html) header and statistics. Use a responsive image that preserves its aspect ratio, with the bird's common name as alternative text. Link it to the original asset. Show the photographer and a Macaulay Library source link beneath the photograph, including any further required credit. Show **View on eBird** whenever the species code is present.

The visitor's browser requests the image directly. Django serves the profile from local data without fetching, proxying or storing images or searching Cornell. If no photograph is recorded, omit the entire figure. If the remote request fails, suppress the broken image and retain the source link. Slow or failed requests must leave the search, card details, power text and attributes usable.

## Evidence and publication checks

The developer's standalone Chrome test displayed Bald Eagle asset `516458921` through an ordinary `<img>` using the 480-pixel CDN URL. The in-app mockup failed to load it. The cause remains unresolved. Verify delivery from the actual portal origin for a signed-out visitor before release.

Confirm that Cornell permits direct CDN display for the portal and verify the required attribution before publication. A successful browser request establishes technical access only. If direct linking is unavailable or unsuitable, evaluate Cornell's [official embedding guidance](https://support.ebird.org/en/support/solutions/articles/48001064570-crediting-media) using the same asset ID. Keep the existing card and independent eBird link available while the display method is unresolved.

## Acceptance checks

| Check | Expected outcome |
|---|---|
| Both card types | Verify the Amethyst Woodstar links to `amewoo1` with no photo. Adding a photo and credit preserves its group, benefit and beak data. Check the same independent link and photo states on standard cards. |
| Uncurated card | With all three keys set to `null`, the card renders without a photo or external link. |
| Independent fields | A species code alone adds only the eBird link. A complete photograph alone displays the photo, credit and asset link. |
| Validation and integrity | A missing key, malformed ID, unpaired or blank credit, unexpected key or invalid species code fails validation before replacement. The database rejects an unpaired ID or credit. |
| Refresh | Adding, replacing and removing a photograph updates only the intended association. Reimporting unchanged JSON preserves the selection and accents. A failed refresh leaves the previous dataset intact. |
| URL construction | The Bald Eagle example produces the three destinations above. Profile rendering makes no server-side call to Cornell. |
| Portal display | A signed-out visitor sees the intended photo and readable credit on desktop and mobile. The image links to the asset and the species link opens eBird. |
| Remote failure | Blocking the image request leaves a usable profile with the source link and no broken image. |
