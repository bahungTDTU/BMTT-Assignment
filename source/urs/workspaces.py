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


def navigation_for(role):
    return tuple(link for link in LINKS.get(role, ()) if policy.allowed(role, link.action))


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
