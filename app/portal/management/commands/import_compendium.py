from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError

from ...services.compendium.compendium_importer import (
    IncompleteRefreshError,
    import_compendium,
)
from ...services.compendium.compendium_loader import CompendiumValidationError


class Command(BaseCommand):
    help = "Validate the JSON dataset and replace all Compendium records in one transaction."

    def handle(self, *args, **options):
        directory = settings.BASE_DIR.parent / "data" / "compendium"
        if options["verbosity"]:
            self.stdout.write(self.style.WARNING(
                f"Validating {directory} before replacing all Compendium records."
            ))

        try:
            counts = import_compendium(data_directory=directory)
        except CompendiumValidationError as exc:
            raise CommandError(f"Compendium validation failed: {exc}") from exc
        except IncompleteRefreshError as exc:
            raise CommandError(f"Compendium refresh rolled back: {exc}") from exc
        except DatabaseError as exc:
            raise CommandError(f"Compendium database import failed: {exc}") from exc

        if options["verbosity"]:
            self.stdout.write("Records imported by table:")
            for table, count in counts.items():
                self.stdout.write(f"  {table}: {count}")
            self.stdout.write(f"Total records imported: {sum(counts.values())}")
            self.stdout.write(self.style.SUCCESS("Compendium import completed successfully."))
