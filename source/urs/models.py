from uuid import uuid4

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q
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


class TermPhase(models.TextChoices):
    PLANNED = "PLANNED", "Planned"
    ACTIVE = "ACTIVE", "Active"
    CLOSED = "CLOSED", "Closed"


class AcademicTerm(models.Model):
    code = models.CharField(max_length=20, unique=True)
    label = models.CharField(max_length=100)
    starts_on = models.DateField(null=True)
    ends_on = models.DateField(null=True)
    phase = models.CharField(max_length=7, choices=TermPhase, default=TermPhase.PLANNED)

    class Meta:
        ordering = ["-starts_on", "code"]
        constraints = [
            models.CheckConstraint(condition=Q(phase__in=TermPhase.values), name="known_term_phase"),
            models.CheckConstraint(
                condition=Q(code="LEGACY", starts_on__isnull=True, ends_on__isnull=True)
                | Q(starts_on__isnull=False, ends_on__isnull=False, starts_on__lte=F("ends_on")),
                name="valid_term_dates",
            ),
        ]

    def __str__(self):
        return self.label


class CatalogCourse(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.code} · {self.title}"


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=100)
    catalog = models.ForeignKey(CatalogCourse, null=True, blank=True, on_delete=models.PROTECT)
    term = models.ForeignKey(AcademicTerm, null=True, blank=True, on_delete=models.PROTECT)
    section = models.CharField(max_length=16, default="01")

    class Meta:
        ordering = ["code"]
        constraints = [
            models.CheckConstraint(
                condition=Q(catalog__isnull=True, term__isnull=True)
                | Q(catalog__isnull=False, term__isnull=False),
                name="paired_course_catalog_and_term",
            ),
            models.UniqueConstraint(fields=["catalog", "term", "section"], name="one_offering_section"),
        ]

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


class WithdrawalReason(models.TextChoices):
    STUDENT_REQUEST = "STUDENT_REQUEST", "Student request"
    ADMINISTRATIVE = "ADMINISTRATIVE", "Administrative change"
    OTHER = "OTHER", "Other"


class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    course = models.ForeignKey(Course, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, choices=EnrollmentStatus,
                              default=EnrollmentStatus.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    withdrawn_at = models.DateTimeField(null=True, blank=True)
    withdrawal_reason = models.CharField(max_length=16, choices=WithdrawalReason, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["student", "course"], name="one_enrollment"),
            models.CheckConstraint(condition=Q(status__in=EnrollmentStatus.values),
                                   name="known_enrollment_status"),
            models.CheckConstraint(condition=Q(withdrawal_reason__in=[*WithdrawalReason.values, ""]),
                                   name="known_withdrawal_reason"),
        ]


class Grade(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.PROTECT)
    score = models.DecimalField(max_digits=4, decimal_places=2)
    updated_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    revision = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(score__gte=0, score__lte=10),
                                   name="grade_between_zero_and_ten"),
            models.CheckConstraint(condition=Q(revision__gte=1), name="positive_grade_revision"),
        ]


class RevisionSource(models.TextChoices):
    BASELINE = "BASELINE", "Baseline snapshot"
    CREATED = "CREATED", "Grade recorded"
    EDITED = "EDITED", "Grade edited"


class GradeRevision(models.Model):
    grade = models.ForeignKey(Grade, on_delete=models.PROTECT, related_name="history")
    revision = models.PositiveIntegerField()
    score = models.DecimalField(max_digits=4, decimal_places=2)
    recorded_by = models.ForeignKey(User, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField()
    source = models.CharField(max_length=8, choices=RevisionSource)

    class Meta:
        ordering = ["-revision"]
        constraints = [
            models.UniqueConstraint(fields=["grade", "revision"], name="one_grade_snapshot_per_revision"),
            models.CheckConstraint(condition=Q(revision__gte=1, score__gte=0, score__lte=10),
                                   name="valid_grade_snapshot"),
            models.CheckConstraint(condition=Q(source__in=RevisionSource.values),
                                   name="known_grade_revision_source"),
        ]


class Event(models.TextChoices):
    LOGIN_SUCCESS = "LOGIN_SUCCESS", "Login succeeded"
    LOGIN_FAILURE = "LOGIN_FAILURE", "Login failed"
    LOGOUT = "LOGOUT", "Logout"
    ROLE_SWITCHED = "ROLE_SWITCHED", "Role selected"
    USER_CREATED = "USER_CREATED", "User created"
    USER_DISABLED = "USER_DISABLED", "User disabled"
    USER_ENABLED = "USER_ENABLED", "User enabled"
    PASSWORD_CHANGED = "PASSWORD_CHANGED", "Password changed"
    SESSIONS_REVOKED = "SESSIONS_REVOKED", "Other sessions revoked"
    SESSION_REVOKED = "SESSION_REVOKED", "Session revoked"
    MFA_CHANGED = "MFA_CHANGED", "Authenticator settings changed"
    MFA_RECOVERED = "MFA_RECOVERED", "Authenticator recovered"
    STEP_UP = "STEP_UP", "Identity verification"
    DATA_EXPORT = "DATA_EXPORT", "Data export"
    DATA_IMPORT = "DATA_IMPORT", "Enrollment import"
    ACCOUNT_RECOVERED = "ACCOUNT_RECOVERED", "Account recovered"
    CATALOG_PROVISIONED = "CATALOG_PROVISIONED", "Catalog or teaching changed"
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
    occurred_at = models.DateTimeField(auto_now_add=True)
    actor = models.ForeignKey(User, null=True, on_delete=models.PROTECT)
    event = models.CharField(max_length=32, choices=Event, db_index=True)
    target = models.CharField(max_length=24)
    target_id = models.PositiveBigIntegerField(null=True)
    result = models.CharField(max_length=8, choices=Result)
    role = models.CharField(max_length=24, choices=Role, blank=True)
    reason = models.CharField(max_length=32, blank=True)
    correlation_id = models.UUIDField(null=True, blank=True, db_index=True, editable=False)

    class Meta:
        ordering = ["-occurred_at", "-pk"]
        indexes = [models.Index(fields=["-occurred_at", "-id"], name="audit_event_timeline_idx")]
        constraints = [
            models.CheckConstraint(condition=Q(event__in=Event.values), name="known_audit_event"),
            models.CheckConstraint(condition=Q(result__in=Result.values), name="known_audit_result"),
            models.CheckConstraint(condition=Q(role__in=[*Role.values, ""]), name="known_audit_role"),
        ]


class LoginAttemptWindow(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    expires_at = models.DateTimeField(db_index=True)
    attempts = models.PositiveIntegerField(default=0)


class TrackedSession(models.Model):
    id = models.UUIDField(default=uuid4, primary_key=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    started_at = models.PositiveBigIntegerField()
    active_at = models.PositiveBigIntegerField()
    expires_at = models.PositiveBigIntegerField(db_index=True)

    class Meta:
        indexes = [models.Index(fields=["user", "-active_at"], name="tracked_session_activity")]


class TotpFactor(models.Model):
    user = models.OneToOneField(User, primary_key=True, on_delete=models.CASCADE)
    key_id = models.CharField(max_length=32)
    ciphertext = models.CharField(max_length=256)
    last_step = models.PositiveBigIntegerField()


class RecoveryCode(models.Model):
    factor = models.ForeignKey(TotpFactor, on_delete=models.CASCADE)
    selector = models.CharField(max_length=12)
    verifier = models.CharField(max_length=128)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["factor", "selector"], name="one_recovery_selector")]


class ChallengeKind(models.TextChoices):
    LOGIN = "LOGIN", "Sign in"
    ENROLL = "ENROLL", "Enroll authenticator"


class IdentityChallenge(models.Model):
    id = models.UUIDField(default=uuid4, primary_key=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    kind = models.CharField(max_length=6, choices=ChallengeKind)
    expires_at = models.PositiveBigIntegerField(db_index=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    key_id = models.CharField(max_length=32, blank=True)
    ciphertext = models.CharField(max_length=256, blank=True)


class EnrollmentPreview(models.Model):
    id = models.UUIDField(default=uuid4, primary_key=True, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    rows = models.JSONField()
    expires_at = models.DateTimeField(db_index=True)
