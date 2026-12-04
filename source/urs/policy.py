from enum import StrEnum

from .models import Course, Enrollment, Grade, Membership, Role, Student, Teaching


class Action(StrEnum):
    PROFILE = "Read student profiles"
    CONTACT = "Update own contact information"
    STUDENT_CREATE = "Create student profiles"
    STUDENT_EDIT = "Edit student records"
    ENROLLMENTS = "Read enrollments and courses"
    ENROLLMENT_MANAGE = "Manage enrollments"
    ROSTER = "Read assigned rosters"
    GRADE_READ = "Read grades"
    GRADE_WRITE = "Create or update grades"
    AUDIT = "Read audit history"
    POLICY = "Read access-control policy"
    ACCOUNT_READ = "Read user accounts"
    ACCOUNT_CREATE = "Create user accounts"
    ACCOUNT_DISABLE = "Disable user accounts"
    ACCOUNT_ENABLE = "Re-enable user accounts"
    ROLE_MANAGE = "Manage account roles"


PERMISSIONS = {
    Role.STUDENT: frozenset({Action.PROFILE, Action.CONTACT, Action.ENROLLMENTS, Action.GRADE_READ}),
    Role.LECTURER: frozenset({Action.ENROLLMENTS, Action.ROSTER, Action.GRADE_READ, Action.GRADE_WRITE}),
    Role.REGISTRAR: frozenset({Action.PROFILE, Action.STUDENT_CREATE, Action.STUDENT_EDIT,
                              Action.ENROLLMENTS, Action.ENROLLMENT_MANAGE, Action.GRADE_READ}),
    Role.AUDITOR: frozenset({Action.AUDIT, Action.POLICY}),
    Role.ADMIN: frozenset({Action.ACCOUNT_READ, Action.ACCOUNT_CREATE, Action.ACCOUNT_DISABLE,
                           Action.ACCOUNT_ENABLE, Action.ROLE_MANAGE}),
}


def allowed(role, action):
    return action in PERMISSIONS.get(role, ())


def role_ids(user):
    return list(Membership.objects.filter(user=user).order_by("role_id")
                .values_list("role_id", flat=True))


def students(user, role):
    if role == Role.STUDENT:
        return Student.objects.filter(user=user)
    if role == Role.REGISTRAR:
        return Student.objects.all()
    return Student.objects.none()


def courses(user):
    return Course.objects.filter(pk__in=Teaching.objects.filter(lecturer=user).values("course_id"))


def enrollments(user, role):
    if role == Role.LECTURER:
        return Enrollment.objects.filter(course__in=courses(user))
    if role in (Role.STUDENT, Role.REGISTRAR):
        return Enrollment.objects.filter(student__in=students(user, role))
    return Enrollment.objects.none()


def grades(user, role):
    return Grade.objects.filter(enrollment__in=enrollments(user, role))
