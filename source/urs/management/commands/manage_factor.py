import getpass
import re
import warnings

from django.core.management import BaseCommand, CommandError
from django.db import connection, transaction

from urs import identity, session_lifecycle
from urs.models import Audit, Event, RecoveryCode, Result, TotpFactor, User


class Command(BaseCommand):
    help = "Rotate factor encryption or enroll a verified user's replacement authenticator."

    def add_arguments(self, parser):
        parser.add_argument("action", choices=("rotate", "recover"))
        parser.add_argument("username")

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_user")
            if cursor.fetchone()[0] != "urs_owner":
                raise CommandError("Use the trusted urs_owner database connection.")

        username = options["username"].strip().lower()
        recovery = options["action"] == "recover"
        if recovery:
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("error", getpass.GetPassWarning)
                    secret = getpass.getpass("Verified account holder's replacement setup key: ").strip().upper()
                    proof = getpass.getpass("Current code from the replacement authenticator: ").strip()
            except (EOFError, getpass.GetPassWarning) as exc:
                raise CommandError("Recovery requires interactive hidden prompts.") from exc
            if not re.fullmatch(r"[A-Z2-7]{32}", secret):
                raise CommandError("The replacement authenticator setup key is invalid.")
            step = identity.time_step(secret, proof)
            if step is None:
                raise CommandError("The replacement authenticator code was not verified.")

        with transaction.atomic():
            user = User.objects.select_for_update().filter(username=username, is_active=True).first()
            factor = TotpFactor.objects.filter(user=user).first() if user else None
            if factor is None:
                raise CommandError("Recovery or rotation requires an enabled account with an authenticator.")
            try:
                if not recovery:
                    secret = identity.secret_for(factor)
                key_id, ciphertext = identity.encrypt(user.pk, secret)
            except identity.FactorUnavailable as exc:
                raise CommandError("The required factor encryption key is unavailable.") from exc
            factor.key_id, factor.ciphertext = key_id, ciphertext
            fields = ["key_id", "ciphertext"]
            if recovery:
                factor.last_step = step
                fields.append("last_step")
                RecoveryCode.objects.filter(factor=factor).delete()
                session_lifecycle.discard_pending(user)
                session_lifecycle.revoke_user_sessions(user)
                user.auth_epoch += 1
                user.save(update_fields=["auth_epoch"])
            factor.save(update_fields=fields)
            Audit.objects.create(event=Event.MFA_RECOVERED if recovery else Event.MFA_CHANGED,
                                 target="user", target_id=user.pk, result=Result.SUCCESS,
                                 reason="TRUSTED_RECOVERY" if recovery else "KEY_ROTATED")
        self.stdout.write("Authenticator updated.")
