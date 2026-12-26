# Bird Compendium

The Bird Compendium will let users browse Wingspan bird cards from the base game and expansions, search by attribute, and compare individual cards.

Users will also be able to explore statistical patterns across groups of cards. A future integration could let players record which birds they played alongside their game results.

The Rulebook Compendium lets visitors choose an edition and game mode, navigate the rules by topic and follow bird references to card profiles.

The Compendium uses the existing `portal` Django application. Bird profiles use PostgreSQL, while rulebooks are rendered from repository-managed Markdown files.

## Specifications

- [Database Design](database-design.md)
- [Rulebook Compendium](rulebook-compendium.md)
