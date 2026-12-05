from django.contrib.sessions.models import Session
from django.core.management import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from urs.models import EnrollmentPreview, IdentityChallenge, LoginAttemptWindow, TrackedSession


class Command(BaseCommand):
    help = "Delete a bounded batch of expired authentication and import preview state."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--limit", type=int, default=250)

    def handle(self, *args, **options):
        now = timezone.now()
        limit = options["limit"]
        if not 1 <= limit <= 5000:
            raise CommandError("Limit must be between 1 and 5000 per table.")
        buckets = (
            ("quota windows", LoginAttemptWindow.objects.filter(expires_at__lte=now)),
            ("Django sessions", Session.objects.filter(expire_date__lt=now)),
            ("session inventory entries", TrackedSession.objects.filter(expires_at__lte=int(now.timestamp()))),
            ("factor challenges", IdentityChallenge.objects.filter(expires_at__lte=int(now.timestamp()))),
            ("import previews", EnrollmentPreview.objects.filter(expires_at__lte=now)),
        )
        with transaction.atomic():
            for label, rows in buckets:
                batch = list(rows.order_by("pk").values_list("pk", flat=True)[:limit])
                if options["dry_run"]:
                    self.stdout.write(f"Expired {label} in batch: {len(batch)}.")
                else:
                    count, _ = rows.filter(pk__in=batch).delete()
                    self.stdout.write(f"Removed {count} expired {label}.")
