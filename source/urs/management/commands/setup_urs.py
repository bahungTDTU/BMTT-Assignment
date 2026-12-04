import os
from pathlib import Path

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management import BaseCommand, CommandError, call_command
from django.db import connection, transaction
from psycopg import sql

from urs.models import User


DATABASE_DIR = Path(__file__).resolve().parents[4] / "database"


def validate_runtime_role(cursor):
    cursor.execute("""
        SELECT oid, rolcanlogin,
               rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls OR rolinherit
        FROM pg_roles
        WHERE rolname = 'urs_app'
    """)
    role_id, can_login, elevated = cursor.fetchone()
    if not can_login or elevated:
        raise CommandError("urs_app requires LOGIN and restricted role attributes.")
    cursor.execute("SELECT EXISTS (SELECT FROM pg_auth_members WHERE member = %s)", [role_id])
    if cursor.fetchone()[0]:
        raise CommandError("urs_app must not have PostgreSQL role memberships.")
    cursor.execute("""
        SELECT EXISTS (SELECT FROM pg_database WHERE datname = current_database() AND datdba = %(role)s)
            OR EXISTS (SELECT FROM pg_namespace WHERE nspowner = %(role)s)
            OR EXISTS (SELECT FROM pg_class WHERE relowner = %(role)s)
            OR EXISTS (SELECT FROM pg_proc WHERE proowner = %(role)s)
    """, {"role": role_id})
    if cursor.fetchone()[0]:
        raise CommandError("urs_app must not own the database or its objects.")


class Command(BaseCommand):
    help = "Migrate and configure a URS database using its trusted owner connection."

    def add_arguments(self, parser):
        parser.add_argument("--demo", action="store_true", help="Load synthetic users and records.")

    def handle(self, *args, **options):
        runtime_password = os.environ.get("URS_APP_PASSWORD", "")
        if len(runtime_password) < 16 or runtime_password == connection.settings_dict["PASSWORD"]:
            raise CommandError("Set a distinct runtime database password of at least 16 characters.")
        demo_password = os.environ.get("URS_DEMO_PASSWORD", "")
        if options["demo"]:
            try:
                validate_password(demo_password)
            except ValidationError as exc:
                raise CommandError("Choose a synthetic demo password that passes validation.") from exc
        self.configure_runtime(runtime_password)
        call_command("migrate", interactive=False)
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute((DATABASE_DIR / "permissions.sql").read_text(encoding="utf-8"))
            if options["demo"]:
                if not User.objects.exists():
                    cursor.execute((DATABASE_DIR / "seed-data.sql").read_text(encoding="utf-8"))
                    for user in User.objects.filter(password="!urs-demo-setup").select_for_update():
                        user.set_password(demo_password)
                        user.save(update_fields=["password"])
            else:
                self.provision_operator()
        self.stdout.write(self.style.SUCCESS("URS setup finished."))

    def configure_runtime(self, password):
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute("SELECT current_user, current_database()")
            owner, database = cursor.fetchone()
            if owner != "urs_owner":
                raise CommandError("Setup requires the trusted urs_owner connection.")
            cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", ["urs_app"])
            if cursor.fetchone() is None:
                cursor.execute("CREATE ROLE urs_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
                               "NOREPLICATION NOBYPASSRLS NOINHERIT")
            validate_runtime_role(cursor)
            cursor.execute(sql.SQL("ALTER ROLE urs_app PASSWORD {}").format(sql.Literal(password)))
            cursor.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC, urs_app").format(
                sql.Identifier(database)))
            cursor.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO urs_app").format(
                sql.Identifier(database)))

    def provision_operator(self):
        from urs.models import Membership, Role, RoleDefinition

        for role in Role:
            RoleDefinition.objects.get_or_create(code=role)
        if Membership.objects.filter(role_id=Role.ADMIN, user__is_active=True).exists():
            return
        username = os.environ.get("URS_BOOTSTRAP_USER", "")
        password = os.environ.get("URS_BOOTSTRAP_PASSWORD", "")
        user = User(username=username)
        try:
            user.full_clean(exclude=["password"])
            validate_password(password, user)
        except ValidationError as exc:
            raise CommandError("Set valid URS_BOOTSTRAP_USER and URS_BOOTSTRAP_PASSWORD.") from exc
        user.set_password(password)
        user.save()
        Membership.objects.create(user=user, role_id=Role.ADMIN)
