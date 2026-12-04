from decimal import Decimal

import pytest
from django.contrib.auth.hashers import check_password, identify_hasher
from django.contrib.sessions.models import Session
from django.db import DatabaseError, IntegrityError, transaction
from django.test import Client
from django.urls import reverse

from conftest import post
from urs import policy, views
from urs.models import Audit, Enrollment, EnrollmentStatus, Event, Grade, Membership, Result, Role, Student, User


def target(name, record):
    return reverse(name, args=[record.pk])


def change_grade(client, grade, score="9.30"):
    return post(client, target("edit_grade", grade), {"score": score, "revision": grade.revision})


def unchanged(grade):
    original = Decimal(grade.score)
    grade.refresh_from_db()
    assert grade.score == original


def test_T01_enabled_account_can_sign_in(sample, sign):
    client = sign(sample.s1)
    assert client.get(reverse("my_profile")).status_code == 200
    assert client.session["active_role"] == Role.STUDENT
    assert Audit.objects.filter(event=Event.LOGIN_SUCCESS, actor=sample.s1).exists()


def test_T02_incorrect_password_uses_generic_error(sample):
    client = Client(enforce_csrf_checks=True)
    client.get(reverse("login"))
    response = post(client, reverse("login"), {"username": sample.s1.username, "password": "incorrect"})
    assert response.status_code == 400
    assert b"Invalid username or password." in response.content
    assert "_auth_user_id" not in client.session


def test_T03_disabled_account_cannot_sign_in(sample):
    client = Client()
    response = client.post(reverse("login"), {"username": sample.disabled.username,
                                              "password": sample.password})
    assert response.status_code == 400
    assert b"Invalid username or password." in response.content
    assert "_auth_user_id" not in client.session


def test_T04_logout_removes_server_side_session(sample, sign):
    client = sign(sample.s1)
    session_key = client.session.session_key
    assert Session.objects.filter(session_key=session_key).exists()
    assert post(client, reverse("logout")).status_code == 302
    assert not Session.objects.filter(session_key=session_key).exists()
    assert client.get(reverse("my_profile")).url == reverse("login")


def test_T05_user_rows_use_salted_argon2id(sample):
    first = User.objects.create_user(username="hash-a", password=sample.password)
    second = User.objects.create_user(username="hash-b", password=sample.password)
    first.refresh_from_db()
    second.refresh_from_db()
    for user in [first, second]:
        assert identify_hasher(user.password).algorithm == "argon2"
        assert "argon2id" in user.password
        assert sample.password not in user.password
        assert check_password(sample.password, user.password)
    assert first.password != second.password


def test_T06_student_sees_own_grade(sample, sign):
    response = sign(sample.s1).get(reverse("my_enrollments"))
    assert response.status_code == 200
    assert b"8.25" in response.content and b"7.50" not in response.content


def test_T07_student_detail_is_scoped_to_owner(sample, sign):
    client = sign(sample.s1)
    assert client.get(target("student_grades", sample.p1)).status_code == 200
    response = client.get(target("student_grades", sample.p2))
    assert response.status_code == 404 and b"7.50" not in response.content
    assert Audit.objects.filter(actor=sample.s1, event=Event.RECORD_ACCESS_DENIED,
                                target_id=sample.p2.pk, result=Result.DENIED).exists()


def test_T08_student_grade_write_denied(sample, sign):
    response = change_grade(sign(sample.s1), sample.g1)
    assert response.status_code == 403
    unchanged(sample.g1)
    assert Audit.objects.filter(event=Event.GRADE_MODIFICATION_DENIED, actor=sample.s1).exists()


def test_T09_lecturer_roster_is_assigned_and_scoped(sample, sign):
    client = sign(sample.l1)
    response = client.get(target("roster", sample.c1))
    assert response.status_code == 200
    assert b"Avery Example" in response.content
    assert b"Robin Example" in response.content
    assert b"7.50" not in response.content
    assert client.get(target("roster", sample.c2)).status_code == 404


def test_T10_grade_change_commits_with_audit(sample, sign):
    assert change_grade(sign(sample.l1), sample.g1).status_code == 302
    sample.g1.refresh_from_db()
    assert sample.g1.score == Decimal("9.30")
    assert sample.g1.updated_by == sample.l1
    assert Audit.objects.filter(event=Event.GRADE_UPDATED, target_id=sample.g1.pk,
                                actor=sample.l1, result=Result.SUCCESS).exists()


def test_T11_unassigned_grade_unchanged(sample, sign):
    response = change_grade(sign(sample.l1), sample.g2)
    assert response.status_code == 404 and b"7.50" not in response.content
    unchanged(sample.g2)
    assert Audit.objects.filter(event=Event.GRADE_MODIFICATION_DENIED, target_id=sample.g2.pk,
                                actor=sample.l1).exists()


def test_T12_registrar_creates_enrollment(sample, sign):
    response = post(sign(sample.registrar), reverse("create_enrollment"),
                    {"student": sample.p1.pk, "course": sample.c3.pk})
    assert response.status_code == 302
    assert Enrollment.objects.filter(student=sample.p1, course=sample.c3,
                                     status=EnrollmentStatus.ACTIVE).count() == 1


def test_T13_registrar_cannot_modify_grade(sample, sign):
    assert change_grade(sign(sample.registrar), sample.g1).status_code == 403
    unchanged(sample.g1)


def test_T14_auditor_reads_audit_history_and_policy(sample, sign):
    client = sign(sample.auditor)
    response = client.get(reverse("audit_log"))
    assert response.status_code == 200 and b"Login succeeded" in response.content
    assert b"form method=\"post\" action=\"/auditor/" not in response.content
    assert client.get(reverse("policy")).status_code == 200


def test_T15_auditor_cannot_edit_student(sample, sign):
    response = post(sign(sample.auditor), target("edit_student", sample.p1),
                    {"code": "S001", "full_name": "Changed", "program": "Computing"})
    assert response.status_code == 403
    sample.p1.refresh_from_db()
    assert sample.p1.full_name == "Avery Example"


def test_T16_administrator_role_assignment_is_audited(sample, sign):
    response = post(sign(sample.admin), target("manage_roles", sample.s2),
                    {"role": Role.LECTURER, "operation": "add"})
    assert response.status_code == 302
    assert Membership.objects.filter(user=sample.s2, role_id=Role.LECTURER).exists()
    assert Audit.objects.filter(event=Event.ROLE_ASSIGNED, actor=sample.admin,
                                target_id=sample.s2.pk, reason=Role.LECTURER).exists()


def test_T17_administrator_has_no_automatic_academic_access(sample, sign):
    client = sign(sample.admin)
    response = client.get(reverse("registrar_grades"))
    assert response.status_code == 403 and b"8.25" not in response.content
    assert client.get(reverse("students")).status_code == 403


def test_T18_login_treats_quoted_text_as_a_literal_username(sample):
    client = Client()
    users = User.objects.count()
    response = client.post(reverse("login"), {"username": "o'connor", "password": sample.password})
    assert response.status_code == 400 and b"Invalid username or password." in response.content
    assert User.objects.count() == users
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db(transaction=True)
def test_T20_denial_is_persisted_with_safe_context(sample, sign):
    client = sign(sample.s1)
    assert change_grade(client, sample.g1).status_code == 403
    log = Audit.objects.get(event=Event.GRADE_MODIFICATION_DENIED, actor=sample.s1)
    assert (log.target, log.target_id, log.result, log.reason, log.role) == (
        "grade", sample.g1.pk, Result.DENIED, "ROLE_NOT_ALLOWED", Role.STUDENT)
    assert log.occurred_at.utcoffset().total_seconds() == 0
    unchanged(sample.g1)


def test_T21_grade_validation_and_database_constraint(sample, sign):
    client = sign(sample.l1)
    for value in ["10.10", "-0.01", "9.123", "not a number", "NaN"]:
        assert change_grade(client, sample.g1, value).status_code == 400
        unchanged(sample.g1)
    with pytest.raises(IntegrityError), transaction.atomic():
        Grade.objects.filter(pk=sample.g1.pk).update(score="10.50")
    unchanged(sample.g1)


def test_T23_multiple_roles_never_combine_permissions(sample, sign):
    client = sign(sample.multi)
    assert client.get(reverse("dashboard")).url == reverse("select_role")
    assert change_grade(client, sample.g1).status_code == 403
    assert post(client, reverse("select_role"), {"role": Role.ADMIN}).status_code == 302
    assert change_grade(client, sample.g1).status_code == 403
    assert client.get(reverse("accounts")).status_code == 200
    assert post(client, reverse("select_role"), {"role": Role.LECTURER}).status_code == 302
    assert change_grade(client, sample.g1).status_code == 302
    assert change_grade(client, sample.g2).status_code == 404
    assert client.get(reverse("accounts")).status_code == 403


def test_T24_role_removal_takes_effect_on_next_request(sample, sign):
    lecturer = sign(sample.l1)
    assert lecturer.get(reverse("courses")).status_code == 200
    assert post(sign(sample.admin), target("manage_roles", sample.l1),
                {"role": Role.LECTURER, "operation": "remove"}).status_code == 302
    assert lecturer.get(reverse("courses")).status_code == 403


def test_T25_grade_write_requires_csrf(sample, sign):
    client = sign(sample.l1)
    url = target("edit_grade", sample.g1)
    assert client.post(url, {"score": "9.30"}).status_code == 403
    unchanged(sample.g1)
    assert Audit.objects.filter(event=Event.GRADE_MODIFICATION_DENIED, actor=sample.l1,
                                reason="CSRF_FAILED").exists()
    assert change_grade(client, sample.g1).status_code == 302


def test_T26_disabling_revokes_existing_access(sample, sign):
    client = sign(sample.s1)
    assert post(sign(sample.admin), target("disable_account", sample.s1)).status_code == 302
    assert client.get(reverse("my_profile")).url == reverse("login")
    assert post(client, reverse("login"), {"username": sample.s1.username,
                                          "password": sample.password}).status_code == 400


def test_T27_admin_cannot_modify_own_roles_or_disable_self(sample, sign):
    client = sign(sample.admin)
    assert post(client, target("manage_roles", sample.admin),
                {"role": Role.LECTURER, "operation": "add"}).status_code == 403
    assert post(client, target("disable_account", sample.admin)).status_code == 403
    assert policy.role_ids(sample.admin) == [Role.ADMIN]
    sample.admin.refresh_from_db()
    assert sample.admin.is_active


def test_T28_withdrawn_or_unassigned_enrollment_cannot_be_graded(sample, sign):
    client = sign(sample.l1)
    sample.fresh.status = EnrollmentStatus.WITHDRAWN
    sample.fresh.save(update_fields=["status"])
    for enrollment in [sample.e2, sample.fresh]:
        assert post(client, target("new_grade", enrollment), {"score": "8.40"}).status_code == 404
    assert not Grade.objects.filter(enrollment=sample.fresh).exists()
    unchanged(sample.g2)


def test_T29_contact_form_rejects_unexpected_fields(sample, sign):
    response = post(sign(sample.s1), target("contact", sample.p1),
                    {"address": "New address", "user": sample.s2.pk, "program": "Other"})
    assert response.status_code == 400
    sample.p1.refresh_from_db()
    assert sample.p1.user == sample.s1 and sample.p1.program == "Computing" and not sample.p1.address


def test_T30_login_failure_bodies_are_equivalent(sample):
    client = Client()
    for username, password in [(sample.s1.username, "wrong"), ("missing", sample.password),
                               (sample.disabled.username, sample.password)]:
        response = client.post(reverse("login"), {"username": username, "password": password})
        assert response.status_code == 400 and b"Invalid username or password." in response.content
        assert username.encode() not in response.content
        assert "_auth_user_id" not in client.session


def test_T31_account_lifecycle_is_audited(sample, sign):
    client = sign(sample.admin)
    assert post(client, reverse("create_account"),
                {"username": "new_audit_user", "password": sample.password}).status_code == 302
    user = User.objects.get(username="new_audit_user")
    for operation in ["add", "remove"]:
        assert post(client, target("manage_roles", user),
                    {"role": Role.STUDENT, "operation": operation}).status_code == 302
    assert post(client, target("disable_account", user)).status_code == 302
    assert post(client, reverse("logout")).status_code == 302
    assert set(Audit.objects.filter(actor=sample.admin).values_list("event", flat=True)) == {
        Event.LOGIN_SUCCESS, Event.USER_CREATED, Event.ROLE_ASSIGNED, Event.ROLE_REMOVED,
        Event.USER_DISABLED, Event.LOGOUT}


def test_T32_error_pages_are_generic(sample, sign, monkeypatch):
    client = sign(sample.l1)
    assert client.get("/missing/").status_code == 404
    assert change_grade(client, sample.g1, "invalid").status_code == 400

    def database_failure(user):
        raise DatabaseError("internal-only-error-marker")

    monkeypatch.setattr(policy, "courses", database_failure)
    client.raise_request_exception = False
    response = client.get(reverse("courses"))
    assert response.status_code == 500
    assert b"Service temporarily unavailable" in response.content
    assert b"internal-only-error-marker" not in response.content and b"Traceback" not in response.content


def test_T34_audit_does_not_record_secret_values(sample, sign):
    client = sign(sample.l1)
    session_key = client.session.session_key
    assert change_grade(client, sample.g1).status_code == 302
    assert post(client, reverse("logout")).status_code == 302
    rows = repr(list(Audit.objects.values()))
    assert sample.password not in rows and session_key not in rows


def test_T35_grade_creation_and_registrar_read(sample, sign):
    response = post(sign(sample.l1), target("new_grade", sample.fresh), {"score": "8.40"})
    assert response.status_code == 302
    record = Grade.objects.get(enrollment=sample.fresh)
    assert Audit.objects.filter(event=Event.GRADE_CREATED, actor=sample.l1,
                                target_id=record.pk).exists()
    response = sign(sample.registrar).get(reverse("registrar_grades"))
    assert response.status_code == 200 and b"8.40" in response.content


def test_T36_audit_history_is_read_only(sample, sign):
    auditor = sign(sample.auditor)
    student = sign(sample.s1)
    assert student.get(reverse("audit_log")).status_code == 403
    before = list(Audit.objects.values())
    assert post(auditor, reverse("audit_log")).status_code == 405
    assert list(Audit.objects.values()) == before


def test_T37_contact_update_respects_ownership(sample, sign):
    client = sign(sample.s1)
    assert post(client, target("contact", sample.p1), {"address": "North Campus"}).status_code == 302
    assert post(client, target("contact", sample.p2), {"address": "Changed"}).status_code == 404
    sample.p1.refresh_from_db()
    sample.p2.refresh_from_db()
    assert sample.p1.address == "North Campus" and not sample.p2.address


def test_T38_login_rotates_session_and_get_is_read_only(sample):
    client = Client(enforce_csrf_checks=True)
    session = client.session
    session["pre_auth"] = True
    session.save()
    previous = session.session_key
    client.get(reverse("login"))
    assert post(client, reverse("login"), {"username": sample.s1.username,
                                          "password": sample.password}).status_code == 302
    assert client.session.session_key != previous
    assert not Session.objects.filter(session_key=previous).exists()
    assert client.get(reverse("logout")).status_code == 405
    unchanged(sample.g1)


def test_T39_mandatory_audit_failure_rolls_back_grade(sample, sign, monkeypatch):
    client = sign(sample.l1)

    def audit_failure(*args, **kwargs):
        raise DatabaseError("controlled audit-write failure")

    monkeypatch.setattr(views, "audit", audit_failure)
    client.raise_request_exception = False
    assert change_grade(client, sample.g1).status_code == 500
    unchanged(sample.g1)


def test_T40_unrecognized_permission_and_unassigned_role_are_denied(sample, sign):
    assert not policy.allowed(Role.ADMIN, "unrecognized action")
    client = sign(sample.s1)
    assert post(client, reverse("select_role"), {"role": Role.ADMIN}).status_code == 400
    assert client.session["active_role"] == Role.STUDENT


def test_T41_registrar_links_only_eligible_account_and_edits_allowed_fields(sample, sign):
    pending = User.objects.create(username="pending-record")
    Membership.objects.create(user=pending, role_id=Role.STUDENT)
    client = sign(sample.registrar)
    route = reverse("create_student")
    assert b"pending-record" in client.get(route).content and b"admin01" not in client.get(route).content
    fields = {"code": "S003", "full_name": "Jordan Example", "program": "Computing"}
    assert post(client, route, {**fields, "user": sample.admin.pk}).status_code == 400
    assert post(client, route, {**fields, "user": pending.pk}).status_code == 302
    record = Student.objects.get(user=pending)
    assert post(client, target("edit_student", record),
                {**fields, "program": "Information Systems"}).status_code == 302
    record.refresh_from_db()
    assert record.program == "Information Systems" and record.user == pending


def test_T42_withdrawal_keeps_grade_history(sample, sign):
    assert post(sign(sample.registrar), target("edit_enrollment", sample.e1),
                {"status": EnrollmentStatus.WITHDRAWN}).status_code == 302
    assert change_grade(sign(sample.l1), sample.g1).status_code == 404
    body = sign(sample.s1).get(reverse("my_enrollments")).content
    assert b"Withdrawn" in body and b"8.25" in body


def test_T43_audit_filter_is_read_only_and_validated(sample, sign):
    sign(sample.l1)
    client = sign(sample.auditor)
    ok = client.get(reverse("audit_log"), {"event": Event.LOGIN_SUCCESS, "result": Result.SUCCESS})
    assert ok.status_code == 200 and b"Login succeeded" in ok.content
    assert client.get(reverse("audit_log"), {"event": "invalid-event"}).status_code == 400
