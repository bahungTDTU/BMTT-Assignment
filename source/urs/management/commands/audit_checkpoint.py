import os
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key, load_pem_public_key
from django.core.management import BaseCommand, CommandError
from django.db import connection

from urs import audit_checkpoint


class Command(BaseCommand):
    help = "Create or verify an independently signed audit snapshot."

    def add_arguments(self, parser):
        modes = parser.add_subparsers(dest="mode", required=True)
        create = modes.add_parser("create")
        create.add_argument("checkpoint", type=Path)
        create.add_argument("--private-key", type=Path, required=True)
        verify = modes.add_parser("verify")
        verify.add_argument("checkpoint", type=Path)
        verify.add_argument("--public-key", type=Path, required=True)
        verify.add_argument("--expected-id", required=True, help="Checkpoint ID from an independent trusted receipt.")

    def handle(self, *args, **options):
        try:
            if options["mode"] == "create":
                self.create(options["checkpoint"], options["private_key"])
            else:
                self.verify(options["checkpoint"], options["public_key"], options["expected_id"])
        except (OSError, TypeError, ValueError) as error:
            if isinstance(error, ValueError):
                raise CommandError(str(error)) from None
            raise CommandError("Unable to read or write the local checkpoint or signing key.") from None

    def create(self, checkpoint, key_path):
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_user")
            if cursor.fetchone()[0] != "urs_owner":
                raise CommandError("Checkpoint creation requires the trusted urs_owner connection.")
        try:
            key = load_pem_private_key(key_path.read_bytes(), password=None)
        except (TypeError, ValueError) as error:
            raise CommandError("Provide a valid Ed25519 operator private key.") from error
        if not isinstance(key, Ed25519PrivateKey):
            raise CommandError("Provide an Ed25519 operator private key.")
        rows = audit_checkpoint.snapshot()
        document, receipt = audit_checkpoint.sign_checkpoint(key, rows)
        if len(document) > audit_checkpoint.MAX_BYTES:
            raise CommandError("Checkpoint exceeds the supported file size.")
        with open(checkpoint, "xb", opener=lambda path, flags: os.open(path, flags, 0o600)) as output:
            output.write(document)
        self.stdout.write(f"Checkpoint ID: {receipt}. Covered rows: {len(rows)}.")

    def verify(self, checkpoint, key_path, expected_id):
        try:
            key = load_pem_public_key(key_path.read_bytes())
        except ValueError as error:
            raise CommandError("Provide a valid trusted Ed25519 public key.") from error
        if not isinstance(key, Ed25519PublicKey):
            raise CommandError("Provide a trusted Ed25519 public key.")
        with checkpoint.open("rb") as source:
            covered = audit_checkpoint.trusted_rows(key, source.read(audit_checkpoint.MAX_BYTES + 1), expected_id)
        check = audit_checkpoint.compare_rows(covered, audit_checkpoint.snapshot())
        self.stdout.write(f"Intact: {check.intact}. Changed: {check.changed}. Missing: {check.missing}. "
                          f"Uncheckpointed: {check.uncheckpointed}.")
        if check.changed or check.missing:
            raise CommandError("The trusted audit checkpoint did not match covered records.")
