# Wingspan Portal Operations Guide

Routine procedures for operating the Wingspan Stats Portal.

## Production Environment

Production runs on Ubuntu with:

- Django / Gunicorn
- PostgreSQL
- Nginx
- Certbot
- Docker Compose

Production uses:

```text
docker-compose.yml
docker-compose.prod.yml
```

Project directory:

```text
~/projects/wingspan-stats-portal
```

## Standard Production Deployment

Application changes should be merged into `main` and pushed before deployment.

On the production server:

```bash
cd ~/projects/wingspan-stats-portal
git pull
```

Rebuild and recreate Django and Nginx:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   up -d --build --force-recreate django nginx
```

The Django entrypoint automatically runs:

```text
python manage.py migrate --noinput
python manage.py collectstatic --noinput
```

Verify:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   ps
```

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   logs --tail=100 django nginx
```

Then verify the public site in a browser.

## Development Environment

Start development:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   up --build
```

Check status:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   ps
```

### Refresh static files during development

The Django entrypoint runs `collectstatic` at container startup. Nginx serves the collected copies from the shared `static_data` volume. After editing or adding CSS, JavaScript, images or other static files while the development containers are running, run this command from the project root in a second terminal.

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec django python manage.py collectstatic --noinput
```

Refresh the local site in your browser. If cached assets still appear, use a hard refresh (`Ctrl+Shift+R`). No container restart or image rebuild is needed.

## Environment Configuration

The real `.env` is not committed to Git.

Use `.env.example` as the reference for required variables.

To copy the local `.env` to production:

```bash
scp .env   <user>@<server>:~/projects/wingspan-stats-portal/.env
```

Recreate affected containers after changing `.env`.

## Database Migrations

Create migration files during development only.

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec django   python manage.py makemigrations
```

Apply pending migrations to the development database.

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec django python manage.py migrate
```

Check the `portal` app's migration status in development. An `[X]` marks an applied migration.

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec django python manage.py showmigrations portal
```

Commit generated migration files to Git.

Production applies pending migrations automatically when Django starts.

Inspect production migration state:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   exec django   python manage.py showmigrations
```

## Import the Bird Compendium

Use `import_compendium` after applying migrations to populate the Compendium for the first time or refresh it from `data/compendium/`. The import is a manual step, including in production.

**Every successful run replaces all rows in the 14 Compendium tables without prompting.** Records absent from the JSON disappear, and edits made only in Django admin are lost. Make lasting corrections in the JSON files. Database IDs may change even when card codes stay the same. The command leaves the schema, players, games, and game results intact.

Run the command from the project root for the intended environment.

### Development

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml exec django python manage.py import_compendium
```

### Production

Confirm the running Django container includes the intended JSON files. If they changed, follow the [standard deployment procedure](#standard-production-deployment) to rebuild and recreate the container before importing.

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec django python manage.py import_compendium
```

### Verify the refresh

Check the per-table counts, total record count, and final message `Compendium import completed successfully.` Repeating the import with unchanged JSON should produce the same counts.

The command validates the full dataset before deleting any rows. Deletion, insertion, and count verification run in one transaction. If any of these steps fails, the transaction rolls back and the previous Compendium remains intact. Review the error, correct the cause, and rerun the same command.

## Production Database Backup

Backups are created manually.

Backup files are stored under:

```text
backups/
```

This directory is ignored by Git except for its placeholder file.

Create a PostgreSQL custom-format backup from the production project root:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   exec -T postgres   pg_dump   -U wingspan_user   -d wingspan   -Fc   > backups/wingspan-prod-YYYY-MM-DD.dump
```

Verify the file exists:

```bash
ls -lh backups/
```

Validate the archive:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   exec -T postgres   pg_restore --list   < backups/wingspan-prod-YYYY-MM-DD.dump
```

Important backups should also be stored outside the production server.

## Refresh Development from Production

This process completely replaces the local `wingspan` database with a production snapshot.

### 1. Transfer the Backup

From the local project root:

```bash
scp <user>@<server>:~/projects/wingspan-stats-portal/backups/wingspan-prod-YYYY-MM-DD.dump   backups/wingspan-prod-YYYY-MM-DD.dump
```

Verify:

```bash
ls -lh backups/
```

### 2. Start Local PostgreSQL

If the development stack is not running:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   up -d
```

### 3. Stop Django and Nginx

Leave PostgreSQL running:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   stop django nginx
```

Verify that only PostgreSQL remains running:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   ps
```

### 4. Drop the Local Database

This destroys the current local `wingspan` database.

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec postgres   psql   -U wingspan_user   -d postgres   -c "DROP DATABASE wingspan WITH (FORCE);"
```

### 5. Recreate an Empty Database

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec postgres   psql   -U wingspan_user   -d postgres   -c "CREATE DATABASE wingspan OWNER wingspan_user;"
```

### 6. Restore the Production Backup

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec -T postgres   pg_restore   -U wingspan_user   -d wingspan   --exit-on-error   --verbose   < backups/wingspan-prod-YYYY-MM-DD.dump
```

### 7. Verify the Restore

List tables:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec postgres   psql   -U wingspan_user   -d wingspan   -c '\dt'
```

Check representative row counts:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec postgres   psql   -U wingspan_user   -d wingspan   -c "SELECT COUNT(*) FROM portal_game;"
```

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec postgres   psql   -U wingspan_user   -d wingspan   -c "SELECT COUNT(*) FROM portal_player;"
```

### 8. Start Development Normally

```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   up --build
```

Then verify the local site and confirm that expected production data is present.

## Service Management

Production status:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   ps
```

Restart production:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   restart
```

Production logs:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   logs
```

Django logs:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   logs django
```

Nginx logs:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   logs nginx
```

## Django Administration

Admin interface:

```text
https://wingspanscores.com/admin/
```

Create a superuser:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   exec django   python manage.py createsuperuser
```

Open a Django shell:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   exec django   python manage.py shell
```

## HTTPS Certificate Renewal

Let's Encrypt certificates expire approximately every 90 days. Renew before expiration.

### 1. Test Renewal

Verify certificate renewal works without modifying the production certificate.

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  run --rm certbot renew --dry-run
```

Expected: `Congratulations, all simulated renewals succeeded`

### 2. Renew Certificate

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  run --rm certbot renew
```

Confirm the output reports a successful renewal. If no renewal is due, Certbot may leave the certificate unchanged.

### 3. Validate and Reload Nginx

Validate the configuration:

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  exec nginx nginx -t
```

If successful, reload Nginx to load the renewed certificate:

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  exec nginx nginx -s reload
```

### 4. Verify HTTPS Certificate

Check the certificate currently served by the production site:

```bash
echo | openssl s_client \
  -connect wingspanscores.com:443 \
  -servername wingspanscores.com 2>/dev/null \
  | openssl x509 -noout -enddate
```

Expected output:

```text
notAfter=Jan 19 15:38:52 2027 GMT
```

Confirm the expiration date is in the future. The actual date changes with each renewal.

Finally, verify that `https://wingspanscores.com` loads without browser security warnings.

## Nginx Validation

Validate configuration:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   exec nginx nginx -t
```

Reload:

```bash
docker compose   -f docker-compose.yml   -f docker-compose.prod.yml   exec nginx nginx -s reload
```

## Troubleshooting

If production is unavailable:

1. Check container status with `docker compose ... ps`.
2. Review Django and Nginx logs.
3. Confirm PostgreSQL is running.
4. Check migration state with `showmigrations`.
5. Validate Nginx with `nginx -t`.
6. Recreate affected containers if necessary.
7. Restore a database backup only when database recovery is required.

## Deployment Checklist

After deployment verify:

- Containers are running.
- Home page loads.
- Games and statistics pages load.
- Login and Django Admin work.
- Expected changes are present.
- Static assets load.
- HTTPS works.
- No unexpected errors appear in Django or Nginx logs.

## Local Development Testing

Open a python shell
```bash
docker compose   -f docker-compose.yml   -f docker-compose.dev.yml   exec django   python manage.py shell
```
