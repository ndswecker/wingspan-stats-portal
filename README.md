# Wingspan Stats Portal

Wingspan Stats Portal helps players record games of Wingspan, compare results with friends, and see how their scores change over time. The **Bird Compendium** brings together card and round goal data from the base game, expansions, and promotional packs.

## Features

- **Game history** — Record scores, review past games, and confirm results with other players.
- **Player statistics** — Track score trends and compare your competitive history with friends.
- **Bird Compendium** — Explore a curated catalog of 707 bird cards across 11 sets, plus 60 bonus cards, 40 hummingbird cards, and 56 round goals.

### Bird Compendium

Which wetland birds can tuck cards? How do their food costs vary across expansions? The Compendium makes it possible to answer these questions by grouping birds by what their powers do, even when the wording differs. Each record also includes the card text, habitats, food cost, nest type, egg capacity, and wingspan.

Administrators can search and filter cards in Django admin today. Player-facing browsing, side-by-side card comparisons, and statistical analysis are planned. See the [Compendium overview](docs/epics/compendium/epic-overview.md) and [database design](docs/epics/compendium/database-design.md) for details.

## Stack

- Django
- PostgreSQL
- Gunicorn
- Nginx
- Docker Compose
- Bootstrap
- Plotly

## Architecture

```text
Browser
   │
 Nginx
   │
Gunicorn / Django
   │
PostgreSQL
```

The project uses layered Docker Compose configuration:

| File | Purpose |
|---|---|
| `docker-compose.yml` | Shared configuration |
| `docker-compose.dev.yml` | Development overrides |
| `docker-compose.prod.yml` | Production overrides |

## Development

Create a `.env` file using `.env.example` as a reference.

Start the development environment:

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.dev.yml \
  up --build
```

The application is available at:

```text
http://localhost
```

Stop the environment:

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.dev.yml \
  down
```

## Database Migrations

After changing Django models, generate migrations:

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.dev.yml \
  exec django \
  python manage.py makemigrations
```

Migration files should be committed to Git.

The Django container automatically applies pending migrations and collects static files when it starts.

## Import the Bird Compendium

After the first startup, run the import manually to populate the Compendium. Run it again whenever the [JSON dataset](data/compendium/) changes. Container startup and deployment do not refresh the data automatically.

**A successful import replaces all Compendium records without prompting.** Make lasting corrections in the JSON files. Changes made only in Django admin will be lost. Player and game data remain intact.

Run the development import from the project root while the containers are running.

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.dev.yml \
  exec django \
  python manage.py import_compendium
```

See the [Compendium import guide](docs/operations.md#import-the-bird-compendium) for production instructions and verification steps.

## Production

Production deployment and maintenance procedures are documented in:

```text
docs/operations.md
```
