from django.core.management import BaseCommand, call_command
from django.utils import timezone

from urs.models import LoginAttemptWindow


class Command(BaseCommand):
    help = "Delete expired authentication quota windows and expired Django sessions."

    def handle(self, *args, **options):
        count, _ = LoginAttemptWindow.objects.filter(expires_at__lte=timezone.now()).delete()
        call_command("clearsessions")
        self.stdout.write(f"Removed {count} expired authentication quota windows.")
