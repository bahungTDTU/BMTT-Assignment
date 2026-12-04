from django.contrib.sessions.models import Session
from django.core.management import BaseCommand
from django.db import transaction
from django.utils import timezone

from urs.models import LoginAttemptWindow


class Command(BaseCommand):
    help = "Delete expired authentication quota windows and expired Django sessions."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        now = timezone.now()
        windows = LoginAttemptWindow.objects.filter(expires_at__lte=now)
        sessions = Session.objects.filter(expire_date__lt=now)
        if options["dry_run"]:
            self.stdout.write(f"Expired quota windows: {windows.count()}. Expired sessions: {sessions.count()}.")
            return
        with transaction.atomic():
            quota_count, _ = windows.delete()
            session_count, _ = sessions.delete()
        self.stdout.write(f"Removed {quota_count} expired authentication quota windows "
                          f"and {session_count} expired sessions.")
