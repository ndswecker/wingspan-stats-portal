# Bird Compendium — BirdCard photographs

**Photograph metadata complete — 747 of 747 cards.** All 12 source files passed the local coverage check. Database refresh, live image delivery and publication checks are separate from this result.

## Goal and scope

A visitor opening a [bird profile](bird-card-search.md) can see a Macaulay Library photograph, identify the photographer and follow a link to the original asset. The independent eBird link remains available if a photograph is removed.

## Completed collection

| Card set | Cards with photograph metadata |
|---|---:|
| Base game | 180 / 180 |
| European | 81 / 81 |
| Oceania | 95 / 95 |
| Asia | 90 / 90 |
| Americas | 111 / 111 |
| Six promo packs (Asia, Canada, Europe, New Zealand, UK and US) | 150 / 150 |
| **Standard BirdCard subtotal** | **707 / 707** |
| HummingbirdCard | 40 / 40 |
| **Total** | **747 / 747** |

The local check parsed all 11 files in `data/compendium/birds/` and `data/compendium/hummingbird_cards.json`. Every record had a nonblank eBird species code, a positive numeric Macaulay Library ID and a nonblank photographer credit. All 747 asset IDs were distinct. This is a snapshot of the collection. Future removals and cards awaiting selection can still use the null states below.

## How the collection was built

### Manual selection

The developer selected the base game photographs and early expansion selections from Macaulay Library galleries. The [reconciled eBird species code](database-design.md#ebird-taxonomy-reconciliation) identified the gallery. Sorting photos by best quality helped narrow the choices. The developer considered clarity at card width and used the card’s bill direction as a visual guide. The selected asset page supplied the ID and photographer credit.

### Featured photographs from eBird

For the remaining expansions, promo packs and hummingbirds, the developer ran a JavaScript helper in the browser console. It visited one eBird species profile at a time in a second tab. This was a data preparation step outside Django. The portal does not repeat it during import or page rendering.

1. Build a batch from cards without photographs in the target file. Preserve earlier selections and printed card names.
2. Open `https://ebird.org/species/{ebird_species_code}`. Check that the new document matches the requested code before reading the first `img.Species-media-image`.
3. Within that image’s enclosing `figure`, find `figcaption.Species-media-credit`. Read the original ID from the Macaulay Library link’s `/photo/{id}` or `/asset/{id}` path. Read the photographer from the copyright span, removing the © marker and surrounding whitespace. Preserve spelling, capitalization, accents, affiliations and other credit characters.
4. Export the species code, original asset ID and photographer together. Match each result by species code within the intended card set. Check for duplicate IDs, incomplete pairs and unmatched codes before editing the source JSON. Keep existing selections unless explicitly replacing them.

**Why the caption matters.** In the Wood Stork experiment, eBird displayed a mirrored image with ID `304101231`. The caption credited Rio Dante and linked to [original asset 114579011](https://macaulaylibrary.org/asset/114579011). The image URL, alt text and button ID all referred to the displayed version. The base game retained its manually selected [Wood Stork photograph](https://macaulaylibrary.org/asset/361429391). Check the original image when bill direction matters.

### Exceptions and maintenance

After a timeout on Common Sandpiper interrupted the first Asia run, the revised helper logged individual timeouts, missing metadata and species redirects for manual review and continued. It stopped on detected access restrictions or three consecutive failures. Successful results remained available in the original tab for export. The developer selected photographs manually for Common Sandpiper, Luzon Bleeding-Heart and Great Grey Owl to complete those batches.

The [card files](database-design.md) remain the source of truth. To replace a photograph, update both the asset ID and credit in the existing record. To remove an unavailable or withdrawn photograph, set both to `null` and retain the species code when applicable. Run the normal [Compendium refresh](data-import.md) and check the profile, credit and links. The refresh replaces database rows, so database-only edits would be lost.

## Card metadata (Option D)

Every card in both datasets requires three flat keys in order — `ebird_species_code`, `macaulay_asset_id` and `photographer`. Use JSON `null` for missing values. The species link and photograph are independent. Always fill or clear the asset ID and photographer together.

Place the keys after `card_set` for standard cards and after `scientific_name` for hummingbird cards. These excerpts show the selected photographs in [hummingbird_cards.json](../../../data/compendium/hummingbird_cards.json) and [core.json](../../../data/compendium/birds/core.json).

```json
{
    "code": "amethyst-woodstar",
    "ebird_species_code": "amewoo1",
    "macaulay_asset_id": "348595891",
    "photographer": "Caio Brito | Brazil Birding Experts"
}
```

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

When a photograph is present, the [profile footer](../../../app/portal/templates/portal/compendium/bird_detail.html) also displays **Photography & Attribution**. It credits the Macaulay Library at the Cornell Lab of Ornithology, acknowledges photographer copyright and describes the portal’s non-commercial educational and informational use. Omit the footer when there is no photograph.

The visitor's browser requests the image directly. Django serves the profile from local data without fetching, proxying or storing images or searching Cornell. If no photograph is recorded, omit the entire figure. If the remote request fails, suppress the broken image and retain the source link. Slow or failed requests must leave the search, card details, power text and attributes usable.

## Evidence and publication checks

The developer's standalone Chrome test displayed Bald Eagle asset `516458921` through an ordinary `<img>` using the 480-pixel CDN URL. The in-app mockup failed to load it. The cause remains unresolved. Verify delivery from the actual portal origin for a signed-out visitor before release.

Confirm that Cornell permits direct CDN display for the portal and verify the required attribution before publication. A successful browser request establishes technical access only. If direct linking is unavailable or unsuitable, evaluate Cornell's [official embedding guidance](https://support.ebird.org/en/support/solutions/articles/48001064570-crediting-media) using the same asset ID. Keep the existing card and independent eBird link available while the display method is unresolved.

## Acceptance checks

| Check | Expected outcome |
|---|---|
| Both card types | Verify the Amethyst Woodstar links to `amewoo1` and asset `348595891` with the credit above. Removing the photo and credit in a test fixture preserves the species link, group, benefit and beak data. Check the same independent link and photo states on standard cards. |
| Uncurated card | With all three keys set to `null`, the card renders without a photo, attribution footer or external link. |
| Independent fields | A species code alone adds only the eBird link. A complete photograph alone displays the photo, credit and asset link. |
| Validation and integrity | A missing key, malformed ID, unpaired or blank credit, unexpected key or invalid species code fails validation before replacement. The database rejects an unpaired ID or credit. |
| Refresh | Adding, replacing and removing a photograph updates only the intended association. Reimporting unchanged JSON preserves the selection and accents. A failed refresh leaves the previous dataset intact. |
| URL construction | The Bald Eagle example produces the three destinations above. Profile rendering makes no server-side call to Cornell. |
| Portal display | A signed-out visitor sees the intended photo and readable credit on desktop and mobile. The image links to the asset and the species link opens eBird. |
| Remote failure | Blocking the image request leaves a usable profile with the source link and no broken image. |
