from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q
from django.utils.crypto import salted_hmac


class User(AbstractUser):
    auth_epoch = models.PositiveIntegerField(default=0, editable=False)

    def _get_session_auth_hash(self, secret=None):
        if self.auth_epoch == 0:
            return super()._get_session_auth_hash(secret=secret)
        return salted_hmac("urs.User.session_epoch", f"{self.password}:{self.auth_epoch}",
                           secret=secret, algorithm="sha256").hexdigest()

    class Meta:
        db_table = "urs_user"
        constraints = [
            models.CheckConstraint(condition=Q(username__regex=r"^[a-z0-9_.-]+$"),
                                   name="normalized_username"),
        ]


class Role(models.TextChoices):
    STUDENT = "STUDENT", "Student"
    LECTURER = "LECTURER", "Lecturer"
    REGISTRAR = "REGISTRAR", "Registrar"
    AUDITOR = "SECURITY_AUDITOR", "Security Auditor"
    ADMIN = "SYSTEM_ADMINISTRATOR", "System Administrator"


class RoleDefinition(models.Model):
    code = models.CharField(max_length=24, primary_key=True, choices=Role)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(code__in=Role.values),
                                               name="known_role")]


class Membership(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="memberships")
    role = models.ForeignKey(RoleDefinition, on_delete=models.PROTECT)
    assigned_by = models.ForeignKey(User, null=True, on_delete=models.PROTECT,
                                    related_name="+")
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "role"],
                                              name="one_membership_per_role")]


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.PROTECT)
    code = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    program = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} · {self.full_name}"


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=100)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} · {self.title}"


class Teaching(models.Model):
    lecturer = models.ForeignKey(User, on_delete=models.PROTECT)
    course = models.ForeignKey(Course, on_delete=models.PROTECT)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["lecturer", "course"],
                                              name="one_teaching_assignment")]


class EnrollmentStatus(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    WITHDRAWN = "WITHDRAWN", "Withdrawn"


class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    course = models.ForeignKey(Course, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, choices=EnrollmentStatus,
                              default=EnrollmentStatus.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["student", "course"], name="one_enrollment"),
            models.CheckConstraint(condition=Q(status__in=EnrollmentStatus.values),
                                   name="known_enrollment_status"),
        ]


class Grade(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.PROTECT)
    score = models.DecimalField(max_digits=4, decimal_places=2)
    updated_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(score__gte=0, score__lte=10),
                                              name="grade_between_zero_and_ten")]


class Event(models.TextChoices):
    LOGIN_SUCCESS = "LOGIN_SUCCESS", "Login succeeded"
    LOGIN_FAILURE = "LOGIN_FAILURE", "Login failed"
    LOGOUT = "LOGOUT", "Logout"
    ROLE_SWITCHED = "ROLE_SWITCHED", "Role selected"
    USER_CREATED = "USER_CREATED", "User created"
    USER_DISABLED = "USER_DISABLED", "User disabled"
    USER_ENABLED = "USER_ENABLED", "User enabled"
    PASSWORD_CHANGED = "PASSWORD_CHANGED", "Password changed"
    ROLE_ASSIGNED = "ROLE_ASSIGNED", "Role assigned"
    ROLE_REMOVED = "ROLE_REMOVED", "Role removed"
    GRADE_CREATED = "GRADE_CREATED", "Grade created"
    GRADE_UPDATED = "GRADE_UPDATED", "Grade updated"
    GRADE_MODIFICATION_DENIED = "GRADE_MODIFICATION_DENIED", "Grade change denied"
    RECORD_ACCESS_DENIED = "RECORD_ACCESS_DENIED", "Record access denied"
    PRIVILEGED_ACTION_DENIED = "PRIVILEGED_ACTION_DENIED", "Action denied"
    STUDENT_RECORD_CHANGED = "STUDENT_RECORD_CHANGED", "Student record changed"
    ENROLLMENT_CHANGED = "ENROLLMENT_CHANGED", "Enrollment changed"


class Result(models.TextChoices):
    SUCCESS = "SUCCESS", "Success"
    FAILURE = "FAILURE", "Failure"
    DENIED = "DENIED", "Denied"


class Audit(models.Model):
    occurred_at = models.DateTimeField(auto_now_add=True, db_index=True)
    actor = models.ForeignKey(User, null=True, on_delete=models.PROTECT)
    event = models.CharField(max_length=32, choices=Event, db_index=True)
    target = models.CharField(max_length=24)
    target_id = models.PositiveBigIntegerField(null=True)
    result = models.CharField(max_length=8, choices=Result)
    role = models.CharField(max_length=24, choices=Role, blank=True)
    reason = models.CharField(max_length=32, blank=True)

    class Meta:
        ordering = ["-occurred_at", "-pk"]
        constraints = [
            models.CheckConstraint(condition=Q(event__in=Event.values), name="known_audit_event"),
            models.CheckConstraint(condition=Q(result__in=Result.values), name="known_audit_result"),
            models.CheckConstraint(condition=Q(role__in=[*Role.values, ""]), name="known_audit_role"),
        ]


class LoginAttemptWindow(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    expires_at = models.DateTimeField(db_index=True)
    attempts = models.PositiveIntegerField(default=0)
