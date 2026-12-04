import re

from django.core.management import BaseCommand, CommandError
from django.db import connection, transaction

from urs.models import Course, Membership, Role, Teaching, User


class Command(BaseCommand):
    help = "Maintain course and teaching data with the trusted setup identity."

    def add_arguments(self, parser):
        actions = parser.add_subparsers(dest="action", required=True)
        course = actions.add_parser("course", help="Create a course or change its title.")
        course.add_argument("code")
        course.add_argument("title")
        for action in ("assign", "unassign"):
            teaching = actions.add_parser(action, help=f"{action.capitalize()} a lecturer.")
            teaching.add_argument("code")
            teaching.add_argument("username")

    @transaction.atomic
    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_user")
            if cursor.fetchone()[0] != "urs_owner":
                raise CommandError("Use the trusted urs_owner database connection.")

        code = options["code"].strip().upper()
        if re.fullmatch(r"[A-Z0-9_-]{1,20}", code) is None:
            raise CommandError("Use between 1 and 20 letters, digits, hyphens or underscores for a course code.")

        action = options["action"]
        if action == "course":
            title = options["title"].strip()
            if not 1 <= len(title) <= 100:
                raise CommandError("Use a course title between 1 and 100 characters.")
            Course.objects.update_or_create(code=code, defaults={"title": title})
            self.stdout.write(f"Saved course {code}.")
            return

        course = Course.objects.filter(code=code).first()
        if course is None:
            raise CommandError("That course does not exist.")
        lecturer = User.objects.select_for_update().filter(username=options["username"].strip().lower()).first()
        if lecturer is None:
            raise CommandError("That account does not exist.")
        if action == "unassign":
            Teaching.objects.filter(lecturer=lecturer, course=course).delete()
            self.stdout.write(f"Removed the teaching assignment for {code}.")
            return
        if not lecturer.is_active or not Membership.objects.filter(user=lecturer, role_id=Role.LECTURER).exists():
            raise CommandError("Teaching assignments require an enabled Lecturer account.")
        Teaching.objects.get_or_create(lecturer=lecturer, course=course)
        self.stdout.write(f"Saved the teaching assignment for {code}.")
