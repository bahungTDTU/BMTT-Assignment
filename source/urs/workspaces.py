from datetime import timedelta
from typing import NamedTuple

from django.db.models import Count, Q
from django.utils import timezone

from . import policy
from .models import Audit, EnrollmentStatus, Event, Membership, Result, Role, User
from .policy import Action


class WorkspaceLink(NamedTuple):
    label: str
    route: str
    action: Action


class WorkspaceTask(NamedTuple):
    label: str
    description: str
    route: str
    action: Action


LINKS = {
    Role.STUDENT: (
        WorkspaceLink("My profile", "my_profile", Action.PROFILE),
        WorkspaceLink("My enrollments and grades", "my_enrollments", Action.GRADE_READ),
        WorkspaceLink("My transcript", "my_transcript", Action.GRADE_READ),
    ),
    Role.LECTURER: (
        WorkspaceLink("Assigned courses", "courses", Action.ROSTER),
    ),
    Role.REGISTRAR: (
        WorkspaceLink("Student records", "students", Action.STUDENT_EDIT),
        WorkspaceLink("Enrollments", "enrollments", Action.ENROLLMENT_MANAGE),
        WorkspaceLink("Grade register", "registrar_grades", Action.GRADE_READ),
    ),
    Role.AUDITOR: (
        WorkspaceLink("Audit history", "audit_log", Action.AUDIT),
        WorkspaceLink("Security activity", "audit_indicators", Action.AUDIT),
        WorkspaceLink("Access-control configuration", "policy", Action.POLICY),
    ),
    Role.ADMIN: (
        WorkspaceLink("Accounts and roles", "accounts", Action.ACCOUNT_READ),
    ),
}

PARENT_PAGES = {
    "contact": "my_profile",
    "student_grades": "my_enrollments",
    "roster": "courses",
    "new_grade": "courses",
    "edit_grade": "courses",
    "create_student": "students",
    "student_record": "students",
    "edit_student": "students",
    "registrar_transcript": "students",
    "create_enrollment": "enrollments",
    "edit_enrollment": "enrollments",
    "enrollment_upload": "enrollments",
    "enrollment_preview": "enrollments",
    "audit_detail": "audit_log",
    "create_account": "accounts",
    "account_detail": "accounts",
    "manage_roles": "accounts",
    "disable_account": "accounts",
    "enable_account": "accounts",
    "factor_enroll": "account_security",
    "factor_codes": "account_security",
    "factor_disable": "account_security",
    "step_up": "account_security",
}

TASKS = {
    Role.STUDENT: (
        WorkspaceTask("Read transcript", "Review your grades by academic term and download your own CSV.",
                      "my_transcript", Action.GRADE_READ),
        WorkspaceTask("Review enrollments", "Find a course, see its enrollment status and check grade availability.",
                      "my_enrollments", Action.GRADE_READ),
        WorkspaceTask("Review contact details", "Open your own profile to update email, phone or address.",
                      "my_profile", Action.PROFILE),
    ),
    Role.LECTURER: (
        WorkspaceTask("Find an assigned offering", "Open a roster and review enrollment status before recording grades.",
                      "courses", Action.ROSTER),
    ),
    Role.REGISTRAR: (
        WorkspaceTask("Find a student", "Review an academic record, edit contact details or open a transcript.",
                      "students", Action.STUDENT_EDIT),
        WorkspaceTask("Manage enrollment", "Create an enrollment or change its status while preserving grade history.",
                      "enrollments", Action.ENROLLMENT_MANAGE),
        WorkspaceTask("Import new enrollments", "Review a bounded CSV before creating any enrollment.",
                      "enrollment_upload", Action.ENROLLMENT_MANAGE),
    ),
    Role.AUDITOR: (
        WorkspaceTask("Investigate an event", "Filter the audit timeline by UTC date, actor, result or request.",
                      "audit_log", Action.AUDIT),
        WorkspaceTask("Review activity signals", "Open the daily volume and observe the documented review thresholds.",
                      "audit_indicators", Action.AUDIT),
        WorkspaceTask("Read the policy", "Inspect the role permissions and current role assignments.",
                      "policy", Action.POLICY),
    ),
    Role.ADMIN: (
        WorkspaceTask("Review user access", "Find enabled and disabled accounts and review their assigned roles.",
                      "accounts", Action.ACCOUNT_READ),
        WorkspaceTask("Provision an account", "Create sign-in access before assigning roles separately.",
                      "create_account", Action.ACCOUNT_CREATE),
    ),
}

WORKSPACE_INTROS = {
    Role.STUDENT: "Review your enrollment activity and private academic record.",
    Role.LECTURER: "Work with assigned offerings, examine your rosters and record grades.",
    Role.REGISTRAR: "Maintain student records and enrollments, and review academic results.",
    Role.AUDITOR: "Review the UTC event timeline and read-only security indicators.",
    Role.ADMIN: "Manage user accounts and role assignments.",
}


def navigation_for(role):
    return tuple(link for link in LINKS.get(role, ()) if policy.allowed(role, link.action))


def tasks_for(role):
    return tuple(task for task in TASKS.get(role, ()) if policy.allowed(role, task.action))


def current_page(route, role):
    if route == "grade_history":
        return {Role.STUDENT: "my_transcript", Role.LECTURER: "courses",
                Role.REGISTRAR: "registrar_grades"}.get(role)
    return PARENT_PAGES.get(route, route)


def metrics_for(user, role):
    active = Q(status=EnrollmentStatus.ACTIVE)
    if role == Role.STUDENT and policy.allowed(role, Action.GRADE_READ):
        records = policy.enrollments(user, role).aggregate(
            enrolled=Count("pk", filter=active), graded=Count("grade"),
        )
        return (("Active enrollments", records["enrolled"]), ("Recorded grades", records["graded"]))
    if role == Role.LECTURER and policy.allowed(role, Action.ROSTER):
        records = policy.enrollments(user, role).aggregate(
            enrolled=Count("pk", filter=active),
            pending=Count("pk", filter=active & Q(grade__isnull=True)),
        )
        return (
            ("Assigned courses", policy.courses(user).count()),
            ("Active enrollments", records["enrolled"]),
            ("Grades to record", records["pending"]),
        )
    if role == Role.REGISTRAR and policy.allowed(role, Action.ENROLLMENT_MANAGE):
        return (
            ("Student records", policy.students(user, role).count()),
            ("Active enrollments", policy.enrollments(user, role).filter(active).count()),
            ("Recorded grades", policy.grades(user, role).count()),
        )
    if role == Role.AUDITOR and policy.allowed(role, Action.AUDIT):
        recent = Audit.objects.filter(occurred_at__gte=timezone.now() - timedelta(hours=24))
        counts = recent.aggregate(
            failed=Count("pk", filter=Q(event=Event.LOGIN_FAILURE)),
            denied=Count("pk", filter=Q(result=Result.DENIED)),
            role_changes=Count("pk", filter=Q(event__in=(Event.ROLE_ASSIGNED, Event.ROLE_REMOVED))),
        )
        return (
            ("Failed sign-ins", counts["failed"]),
            ("Denied actions", counts["denied"]),
            ("Role changes", counts["role_changes"]),
        )
    if role == Role.ADMIN and policy.allowed(role, Action.ACCOUNT_READ):
        counts = User.objects.aggregate(
            enabled=Count("pk", filter=Q(is_active=True)),
            disabled=Count("pk", filter=Q(is_active=False)),
        )
        return (
            ("Enabled accounts", counts["enabled"]),
            ("Disabled accounts", counts["disabled"]),
            ("Role memberships", Membership.objects.count()),
        )
    return ()
