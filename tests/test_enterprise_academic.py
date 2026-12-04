from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from threading import Barrier

import pytest
from django.core.management import CommandError, call_command
from django.db import connections
from django.urls import reverse

from conftest import post
from urs.models import (
    AcademicTerm, Audit, Course, Enrollment, EnrollmentStatus, Event, Grade, GradeRevision,
    Membership, RevisionSource, Role, TermPhase, User, WithdrawalReason,
)


def submit_concurrently(*requests):
    start = Barrier(len(requests), timeout=15)

    def submit(client, route, data):
        try:
            start.wait()
            return post(client, route, data).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=len(requests)) as pool:
        futures = [pool.submit(submit, *request) for request in requests]
        return sorted(future.result(timeout=20) for future in futures)


def test_E_ACA_01_dated_offerings_have_distinct_identity_and_preserve_closed_term_reads(sample, sign):
    output = StringIO()

    def catalog(*args):
        return call_command("manage_catalog", *args, stdout=output)

    catalog("catalog", "SE305", "Secure Engineering")
    catalog("term", "F26", "Autumn 2026", "2026-09-01", "2026-12-20")
    with pytest.raises(CommandError, match="sequence"):
        catalog("term-phase", "F26", "CLOSED")
    catalog("term-phase", "F26", "ACTIVE")
    catalog("offering", "SE305-F26-01", "SE305", "F26", "01")
    catalog("offering", "SE305-F26-01", "SE305", "F26", "01")
    with pytest.raises(CommandError, match="already have an offering"):
        catalog("offering", "DUPLICATE", "SE305", "F26", "01")
    catalog("term", "S27", "Spring 2027", "2027-01-11", "2027-05-15")
    catalog("offering", "SE305-S27-01", "SE305", "S27", "01")
    course = Course.objects.get(code="SE305-F26-01")
    assert Course.objects.get(code="SE305-S27-01").catalog == course.catalog
    catalog("assign", course.code, sample.l1.username)
    registrar = sign(sample.registrar)
    assert post(registrar, reverse("create_enrollment"), {"student": sample.p1.pk, "course": course.pk}).status_code == 302
    enrollment = Enrollment.objects.get(student=sample.p1, course=course)
    assert post(sign(sample.l1), reverse("new_grade", args=[enrollment.pk]), {"score": "8.60"}).status_code == 302
    catalog("term-phase", "F26", "CLOSED")
    assert AcademicTerm.objects.get(code="F26").phase == TermPhase.CLOSED
    transcript = sign(sample.s1).get(reverse("my_transcript"))
    assert b"Autumn 2026" in transcript.content and b"8.60" in transcript.content
    assert b"Spring 2027" not in transcript.content
    grade = Grade.objects.get(enrollment=enrollment)
    assert grade.history.get().source == RevisionSource.CREATED


@pytest.mark.django_db(transaction=True)
def test_E_ACA_02_parallel_registrars_cannot_duplicate_an_enrollment(sample, sign):
    another = User.objects.create(username="registrar02", password=sample.registrar.password)
    Membership.objects.create(user=another, role_id=Role.REGISTRAR)
    route = reverse("create_enrollment")
    data = {"student": sample.p1.pk, "course": sample.c3.pk}
    assert submit_concurrently((sign(sample.registrar), route, data),
                               (sign(another), route, data)) == [302, 400]
    assert Enrollment.objects.filter(student=sample.p1, course=sample.c3).count() == 1


def test_E_ACA_03_withdrawal_reason_and_recorded_grade_are_retained(sample, sign):
    registrar = sign(sample.registrar)
    path = reverse("edit_enrollment", args=[sample.e1.pk])
    assert post(registrar, path, {"status": "WITHDRAWN", "reason": WithdrawalReason.STUDENT_REQUEST}).status_code == 302
    sample.e1.refresh_from_db()
    timestamp = sample.e1.withdrawn_at
    assert timestamp and sample.e1.withdrawal_reason == WithdrawalReason.STUDENT_REQUEST
    assert post(registrar, path, {"status": "WITHDRAWN"}).status_code == 302
    sample.e1.refresh_from_db()
    assert sample.e1.withdrawn_at == timestamp
    change = post(sign(sample.l1), reverse("edit_grade", args=[sample.g1.pk]),
                  {"score": "9.00", "revision": 1})
    assert change.status_code == 404
    transcript = sign(sample.s1).get(reverse("my_transcript"))
    assert b"Withdrawn" in transcript.content and b"8.25" in transcript.content
    assert sample.g1.history.count() == 1


def test_E_ACA_04_edit_requires_a_version_from_the_form(sample, sign):
    client = sign(sample.l1)
    url = reverse("edit_grade", args=[sample.g1.pk])
    assert client.get(url).context["form"]["revision"].value() == 1
    assert post(client, url, {"score": "9.50"}).status_code == 400
    assert post(client, url, {"score": "9.50", "revision": "incorrect"}).status_code == 400
    sample.g1.refresh_from_db()
    assert str(sample.g1.score) == "8.25" and sample.g1.revision == 1
    assert sample.g1.history.count() == 1


@pytest.mark.django_db(transaction=True)
def test_E_ACA_05_concurrent_edit_commits_one_revision_and_audits_conflict(sample, sign):
    first = sign(sample.l1)
    second = sign(sample.multi)
    assert post(second, reverse("select_role"), {"role": Role.LECTURER}).status_code == 302
    route = reverse("edit_grade", args=[sample.g1.pk])
    requests = [(client, route, {"score": score, "revision": client.get(route).context["form"]["revision"].value()})
                for client, score in ((first, "8.40"), (second, "8.70"))]
    assert submit_concurrently(*requests) == [302, 409]
    sample.g1.refresh_from_db()
    history = list(sample.g1.history.all())
    assert [item.revision for item in history] == [2, 1]
    assert history[0].recorded_by_id == sample.g1.updated_by_id
    assert history[0].score == sample.g1.score
    assert str(history[1].score) == "8.25"
    assert Audit.objects.filter(event=Event.GRADE_UPDATED, target_id=sample.g1.pk).count() == 1
    assert Audit.objects.filter(event=Event.GRADE_MODIFICATION_DENIED, target_id=sample.g1.pk,
                                reason="STALE_GRADE_REVISION").count() == 1


@pytest.mark.django_db(transaction=True)
def test_E_ACA_06_withdrawal_and_grade_edit_follow_enrollment_lock_order(sample, sign):
    grade_path = reverse("edit_grade", args=[sample.g1.pk])
    enrollment_path = reverse("edit_enrollment", args=[sample.e1.pk])
    result = submit_concurrently(
        (sign(sample.l1), grade_path, {"score": "9.60", "revision": 1}),
        (sign(sample.registrar), enrollment_path, {"status": EnrollmentStatus.WITHDRAWN}),
    )
    sample.e1.refresh_from_db()
    sample.g1.refresh_from_db()
    assert sample.e1.status == EnrollmentStatus.WITHDRAWN
    withdrawal = Audit.objects.get(event=Event.ENROLLMENT_CHANGED, target_id=sample.e1.pk)
    if result == [302, 302]:
        edit = Audit.objects.get(event=Event.GRADE_UPDATED, target_id=sample.g1.pk)
        assert edit.pk < withdrawal.pk
        assert str(sample.g1.score) == "9.60" and sample.g1.history.count() == 2
    else:
        assert result == [302, 404]
        denial = Audit.objects.get(event=Event.GRADE_MODIFICATION_DENIED, target_id=sample.g1.pk)
        assert denial.pk > withdrawal.pk
        assert str(sample.g1.score) == "8.25" and sample.g1.history.count() == 1


def test_E_ACA_07_transcript_and_grade_history_use_academic_scope(sample, sign):
    own = sign(sample.s1)
    assert b"8.25" in own.get(reverse("my_transcript")).content
    assert b"7.50" not in own.get(reverse("my_transcript")).content
    history = reverse("grade_history", args=[sample.g2.pk])
    assert own.get(history).status_code == 404
    assert sign(sample.l1).get(history).status_code == 404
    assert sign(sample.auditor).get(history).status_code == 403
    assert sign(sample.admin).get(history).status_code == 403
    registrar = sign(sample.registrar)
    assert b"7.50" in registrar.get(reverse("registrar_transcript", args=[sample.p2.pk])).content
    assert registrar.get(history).status_code == 200
    assert post(registrar, reverse("edit_grade", args=[sample.g2.pk]), {"score": "9.20", "revision": 1}).status_code == 403
    assert GradeRevision.objects.filter(grade=sample.g2).count() == 1
