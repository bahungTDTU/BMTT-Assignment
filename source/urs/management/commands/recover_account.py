import getpass
import warnings

from django.contrib.auth.hashers import check_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management import BaseCommand, CommandError
from django.db import connection, transaction

from urs import session_lifecycle
from urs.models import Audit, Event, Result, User


class Command(BaseCommand):
    help = "Set a replacement password and revoke all sessions for an enabled account."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_user")
            if cursor.fetchone()[0] != "urs_owner":
                raise CommandError("Use the trusted urs_owner database connection.")

        username = options["username"].strip().lower()
        if not User.objects.filter(username=username, is_active=True).exists():
            raise CommandError("An enabled account is required for recovery.")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                password = getpass.getpass("New password: ")
                confirmation = getpass.getpass("Confirm new password: ")
        except (EOFError, getpass.GetPassWarning) as exc:
            raise CommandError("Recovery requires an interactive hidden password prompt.") from exc
        if password != confirmation:
            raise CommandError("The passwords did not match.")

        with transaction.atomic():
            user = User.objects.select_for_update().filter(username=username, is_active=True).first()
            if user is None:
                raise CommandError("An enabled account is required for recovery.")
            try:
                validate_password(password, user)
            except ValidationError as exc:
                raise CommandError(" ".join(exc.messages)) from exc
            if check_password(password, user.password):
                raise CommandError("Use a different password for recovery.")
            user.set_password(password)
            user.auth_epoch += 1
            user.save(update_fields=["password", "auth_epoch"])
            session_lifecycle.revoke_user_sessions(user)
            session_lifecycle.discard_pending(user)
            Audit.objects.create(event=Event.ACCOUNT_RECOVERED, target="user", target_id=user.pk,
                                 result=Result.SUCCESS, reason="TRUSTED_RECOVERY")
        self.stdout.write("Account recovered. Sign in again with the replacement password.")
