import re
from datetime import date

from django.core.management import BaseCommand, CommandError
from django.db import IntegrityError, connection, transaction

from urs.models import (
    AcademicTerm, Audit, CatalogCourse, Course, Event, Membership, Result, Role, Teaching, TermPhase,
    User,
)


def normalized_code(value, maximum=20):
    code = value.strip().upper()
    if not re.fullmatch(rf"[A-Z0-9_-]{{1,{maximum}}}", code):
        raise CommandError(f"Use at most {maximum} letters, digits, hyphens or underscores.")
    return code


def label_text(value):
    label = value.strip()
    if not 1 <= len(label) <= 100:
        raise CommandError("Use a label between 1 and 100 characters.")
    return label


def record_change(target, pk, reason):
    Audit.objects.create(event=Event.CATALOG_PROVISIONED, target=target, target_id=pk,
                         result=Result.SUCCESS, reason=reason)


class Command(BaseCommand):
    help = "Maintain course and teaching data with the trusted setup identity."

    def add_arguments(self, parser):
        actions = parser.add_subparsers(dest="action", required=True)
        course = actions.add_parser("course", help="Create a course or change its title.")
        course.add_argument("code")
        course.add_argument("title")
        catalog = actions.add_parser("catalog", help="Maintain the catalog title for future offerings.")
        catalog.add_argument("code")
        catalog.add_argument("title")
        term = actions.add_parser("term", help="Create a planned academic term.")
        term.add_argument("code")
        term.add_argument("label")
        term.add_argument("starts_on", type=date.fromisoformat)
        term.add_argument("ends_on", type=date.fromisoformat)
        phase = actions.add_parser("term-phase", help="Advance a term from planned to active to closed.")
        phase.add_argument("code")
        phase.add_argument("phase", choices=(TermPhase.ACTIVE, TermPhase.CLOSED))
        offering = actions.add_parser("offering", help="Provision a catalog course for a term and section.")
        offering.add_argument("code")
        offering.add_argument("catalog")
        offering.add_argument("term")
        offering.add_argument("section")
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

        code = normalized_code(options["code"])
        action = options["action"]
        match action:
            case "catalog":
                catalog, changed = self.save_catalog(code, label_text(options["title"]))
                if changed:
                    record_change("catalog", catalog.pk, "CATALOG_SAVED")
                self.stdout.write(f"Saved catalog course {code}.")
            case "course":
                self.save_legacy_course(code, label_text(options["title"]))
            case "term":
                self.save_term(code, options)
            case "term-phase":
                self.advance_term(code, options["phase"])
            case "offering":
                self.save_offering(code, options)
            case _:
                self.manage_teaching(code, options["username"], action)

    def save_catalog(self, code, title):
        item, created = CatalogCourse.objects.select_for_update().get_or_create(
            code=code, defaults={"title": title},
        )
        if not created and item.title != title:
            item.title = title
            item.save(update_fields=["title"])
            return item, True
        return item, created

    def save_legacy_course(self, code, title):
        term, _ = AcademicTerm.objects.get_or_create(
            code="LEGACY", defaults={"label": "Legacy term", "phase": TermPhase.ACTIVE},
        )
        course, created = Course.objects.select_for_update().get_or_create(
            code=code, defaults={"title": title},
        )
        if course.term_id is not None and course.term_id != term.pk:
            raise CommandError("Use the catalog command for a scheduled offering.")
        catalog, catalog_changed = self.save_catalog(code, title)
        course_changed = (course.title, course.term_id, course.catalog_id) != (title, term.pk, catalog.pk)
        if course_changed:
            course.title, course.term, course.catalog = title, term, catalog
            course.save(update_fields=["title", "term", "catalog"])
        if course_changed or created or catalog_changed:
            record_change("course", course.pk, "LEGACY_COURSE_SAVED")
        self.stdout.write(f"Saved course {code}.")

    def save_term(self, code, options):
        if code == "LEGACY":
            raise CommandError("LEGACY is reserved for the undated baseline.")
        starts, ends = options["starts_on"], options["ends_on"]
        if starts > ends:
            raise CommandError("The end date must be on or after the start date.")
        values = {"label": label_text(options["label"]), "starts_on": starts, "ends_on": ends}
        term, created = AcademicTerm.objects.get_or_create(code=code, defaults=values)
        if not created and any(getattr(term, field) != value for field, value in values.items()):
            raise CommandError("This term code already refers to different dates or a different label.")
        if created:
            record_change("term", term.pk, "TERM_CREATED")
        self.stdout.write(f"Saved term {code}.")

    def advance_term(self, code, phase):
        term = AcademicTerm.objects.select_for_update().filter(code=code).first()
        if term is None or term.code == "LEGACY":
            raise CommandError("Select an existing dated term.")
        if term.phase != phase:
            allowed = {TermPhase.PLANNED: TermPhase.ACTIVE, TermPhase.ACTIVE: TermPhase.CLOSED}
            if allowed.get(term.phase) != phase:
                raise CommandError("Use the planned → active → closed sequence.")
            term.phase = phase
            term.save(update_fields=["phase"])
            record_change("term", term.pk, f"TERM_{phase}")
        self.stdout.write(f"Term {code} is {term.get_phase_display()}.")

    def save_offering(self, code, options):
        catalog = CatalogCourse.objects.filter(code=normalized_code(options["catalog"])).first()
        term = AcademicTerm.objects.select_for_update().filter(code=normalized_code(options["term"])).first()
        section = normalized_code(options["section"], maximum=16)
        if catalog is None or term is None:
            raise CommandError("Choose an existing catalog course and academic term.")
        values = {"catalog": catalog, "term": term, "section": section}
        try:
            with transaction.atomic():
                course, created = Course.objects.get_or_create(
                    code=code, defaults={"title": catalog.title, **values},
                )
        except IntegrityError as exc:
            raise CommandError("That catalog, term and section already have an offering.") from exc
        if not created and (course.catalog_id, course.term_id, course.section) != (catalog.pk, term.pk, section):
            raise CommandError("This offering code already refers to a different catalog, term or section.")
        if created:
            record_change("course", course.pk, "OFFERING_CREATED")
        self.stdout.write(f"Saved offering {code}.")

    def manage_teaching(self, code, username, action):
        course = Course.objects.filter(code=code).first()
        if course is None:
            raise CommandError("That course does not exist.")
        lecturer = User.objects.select_for_update().filter(username=username.strip().lower()).first()
        if lecturer is None:
            raise CommandError("That account does not exist.")
        if action == "unassign":
            removed, _ = Teaching.objects.filter(lecturer=lecturer, course=course).delete()
            if removed:
                record_change("course", course.pk, "TEACHING_REMOVED")
            self.stdout.write(f"Removed the teaching assignment for {code}.")
            return
        if not lecturer.is_active or not Membership.objects.filter(user=lecturer, role_id=Role.LECTURER).exists():
            raise CommandError("Teaching assignments require an enabled Lecturer account.")
        _, created = Teaching.objects.get_or_create(lecturer=lecturer, course=course)
        if created:
            record_change("course", course.pk, "TEACHING_ASSIGNED")
        self.stdout.write(f"Saved the teaching assignment for {code}.")
