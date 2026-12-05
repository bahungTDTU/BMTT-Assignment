import csv
import io
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import close_old_connections
from django.urls import reverse
from playwright.sync_api import expect, sync_playwright

from conftest import post
from urs import exchange, exchange_views
from urs.models import Audit, Course, Enrollment, EnrollmentPreview, Event, Membership, Role, Student


def csv_rows(response):
    return list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))


def csv_upload(codes):
    table = io.StringIO(newline="")
    csv.writer(table).writerows([exchange.IMPORT_HEADER, *codes])
    return SimpleUploadedFile("enrollment.csv", table.getvalue().encode("utf-8"), content_type="text/csv")


def new_preview(client, sample):
    response = post(client, reverse("enrollment_upload"), {
        "file": csv_upload([(sample.p1.code, sample.c3.code), (sample.p2.code, sample.c3.code)]),
    })
    assert response.status_code == 302
    return response.url


def test_E3_XCH_01_student_export_preserves_scope_and_neutralizes_spreadsheet_prefix(sample, sign):
    text = ' \t＝Résumé, "Foundations"'
    Course.objects.filter(pk=sample.c1.pk).update(title=text)
    client = sign(sample.s1)
    response = client.get(reverse("transcript_export"))
    assert response.status_code == 200 and "no-store" in response.headers["Cache-Control"]
    assert response.headers["Content-Disposition"] == 'attachment; filename="student-transcript.csv"'
    assert csv_rows(response) == [
        ["Offering code", "Offering", "Term", "Status", "Grade / 10"],
        [sample.c1.code, f"Text: {text}", "—", "Active", "8.25"],
    ]
    assert Course.objects.filter(pk=sample.c1.pk, title=text).exists()
    assert Audit.objects.filter(event=Event.DATA_EXPORT, actor=sample.s1, reason="TRANSCRIPT_ROWS_1").exists()
    assert sign(sample.registrar).get(reverse("transcript_export")).status_code == 403


def test_E3_XCH_02_lecturer_exports_only_assigned_and_filtered_roster(sample, sign):
    client = sign(sample.l1)
    assigned = reverse("roster_export", args=[sample.c1.pk])
    response = client.get(assigned, {"q": sample.p1.code})
    assert csv_rows(response) == [["Student ID", "Name", "Status", "Grade / 10"],
                                  [sample.p1.code, sample.p1.full_name, "Active", "8.25"]]
    assert client.get(assigned, {"q": "x" * 81}).status_code == 400
    other = client.get(reverse("roster_export", args=[sample.c2.pk]))
    assert other.status_code == 404 and b"7.50" not in other.content and b"text/csv" not in other.content
    current_route = reverse("roster", args=[sample.c1.pk])
    assert b"Download roster CSV" in client.get(current_route, {"q": sample.p1.code}).content


def test_E3_XCH_03_export_row_and_byte_limits_fail_without_partial_download(sample, sign, monkeypatch):
    client = sign(sample.l1)
    route = reverse("roster_export", args=[sample.c1.pk])
    monkeypatch.setattr(exchange, "MAX_EXPORT_ROWS", 1)
    response = client.get(route)
    assert response.status_code == 400 and "Content-Disposition" not in response.headers
    monkeypatch.setattr(exchange, "MAX_EXPORT_ROWS", 500)
    monkeypatch.setattr(exchange, "MAX_EXPORT_BYTES", 40)
    assert client.get(route).status_code == 400
    assert not Audit.objects.filter(event=Event.DATA_EXPORT, reason__startswith="ROSTER_ROWS").exists()


def test_E3_XCH_04_import_preview_has_no_writes_and_confirmation_is_idempotent(sample, sign):
    registrar = sign(sample.registrar)
    target = new_preview(registrar, sample)
    assert Enrollment.objects.filter(course=sample.c3).count() == 0
    assert registrar.get(target).status_code == 200
    assert registrar.post(target).status_code == 403
    response = post(registrar, target)
    assert response.status_code == 200 and b"Created 2 new enrollments" in response.content
    assert Enrollment.objects.filter(course=sample.c3).count() == 2
    assert EnrollmentPreview.objects.filter(user=sample.registrar).count() == 0
    assert post(registrar, target).status_code == 404
    ids = Enrollment.objects.filter(course=sample.c3).values_list("pk", flat=True)
    assert Audit.objects.filter(event=Event.ENROLLMENT_CHANGED, target_id__in=ids, reason="CREATED").count() == 2


@pytest.mark.parametrize("body", [
    b"student_code,offering_code\nS001,NW110\nS001,NW110\n",
    b"student_code,offering_code,grade\nS001,NW110,9",
    b"student_code,offering_code\ninvalid,\xff",
    b"student_code,offering_code\nS001,=plain-code",
    b"student_code,offering_code\n" + b"x" * (49 * 1024),
    b"student_code,offering_code\n" + b"".join(f"S{i},NW110\n".encode() for i in range(51)),
])
def test_E3_XCH_05_malformed_duplicate_or_oversized_upload_creates_no_preview(sample, sign, body):
    client = sign(sample.registrar)
    file = SimpleUploadedFile("demo-input.csv", body)
    response = post(client, reverse("enrollment_upload"), {"file": file})
    assert response.status_code == 400
    assert not EnrollmentPreview.objects.exists()
    assert not Enrollment.objects.filter(course=sample.c3).exists()
    assert not Audit.objects.filter(reason__contains="demo-input.csv").exists()


def test_E3_XCH_05_oversized_multipart_request_is_rejected_before_parsing(sample, sign):
    client = sign(sample.registrar)
    response = post(client, reverse("enrollment_upload"), {"file": SimpleUploadedFile("large.csv", b"x" * 65_536)})
    assert response.status_code == 413
    assert not EnrollmentPreview.objects.exists()


def test_E3_XCH_06_preview_scope_replacement_and_stale_data_are_rechecked(sample, sign):
    client = sign(sample.registrar)
    previous = new_preview(client, sample)
    current = new_preview(client, sample)
    assert previous != current and post(client, previous).status_code == 404
    assert sign(sample.s1).get(current).status_code == 403
    assert sign(sample.admin).get(current).status_code == 403
    Student.objects.filter(pk=sample.p1.pk).update(code="S003")
    assert post(client, current).status_code == 409
    assert not Enrollment.objects.filter(course=sample.c3).exists()
    Membership.objects.filter(user=sample.registrar, role_id=Role.REGISTRAR).delete()
    assert post(client, current).status_code == 403


@pytest.mark.parametrize("revocation", ["role", "account"])
def test_E3_XCH_06_restored_permissions_do_not_reopen_an_earlier_preview(sample, sign, revocation):
    admin = sign(sample.admin)
    prior = new_preview(sign(sample.registrar), sample)
    user_id = sample.registrar.pk
    if revocation == "role":
        manage = reverse("manage_roles", args=[user_id])
        for operation in ("remove", "add"):
            assert post(admin, manage, {"operation": operation, "role": Role.REGISTRAR}).status_code == 302
    else:
        for route in ("disable_account", "enable_account"):
            assert post(admin, reverse(route, args=[user_id])).status_code == 302
    assert post(sign(sample.registrar), prior).status_code == 404
    assert not Enrollment.objects.filter(course=sample.c3).exists()


@pytest.mark.django_db(transaction=True)
def test_E3_XCH_07_concurrent_confirm_commits_once(sample, sign):
    first, second = sign(sample.registrar), sign(sample.registrar)
    target = new_preview(first, sample)
    barrier = Barrier(2)

    def confirm(client):
        close_old_connections()
        try:
            barrier.wait(timeout=8)
            return post(client, target).status_code
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as executor:
        assert sorted(executor.map(confirm, [first, second])) == [200, 404]
    assert Enrollment.objects.filter(course=sample.c3).count() == 2
    assert Audit.objects.filter(event=Event.DATA_IMPORT, reason="COMMITTED_ROWS_2").count() == 1


def test_E3_XCH_08_failed_import_audit_rolls_back_all_enrollments(sample, sign, monkeypatch):
    client = sign(sample.registrar)
    client.raise_request_exception = False
    preview = new_preview(client, sample)
    original = exchange_views.audit

    def reject_commit(request, event, *args, **kwargs):
        if event == Event.DATA_IMPORT and kwargs.get("reason") == "COMMITTED_ROWS_2":
            raise RuntimeError("Synthetic audit service failure")
        return original(request, event, *args, **kwargs)

    monkeypatch.setattr(exchange_views, "audit", reject_commit)
    assert post(client, preview).status_code == 500
    assert not Enrollment.objects.filter(course=sample.c3).exists()
    assert not Audit.objects.filter(event=Event.ENROLLMENT_CHANGED).exists()
    assert client.get(preview).status_code == 200


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
def test_E3_XCH_09_browser_upload_preview_confirm_and_download(live_server, sample):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        registrar = browser.new_page(viewport={"width": 390, "height": 800})
        registrar.goto(f"{live_server.url}/login/")
        registrar.get_by_label("Username").fill(sample.registrar.username)
        registrar.get_by_label("Password").fill(sample.password)
        registrar.get_by_role("button", name="Sign in").click()
        registrar.get_by_role("button", name="Workspace menu").click()
        registrar.get_by_role("navigation", name="Workspace", exact=True).get_by_role(
            "link", name="Enrollments", exact=True).click()
        registrar.get_by_role("link", name="Import enrollment CSV").click()
        registrar.get_by_label("Enrollment CSV").set_input_files({
            "name": "synthetic.csv", "mimeType": "text/csv",
            "buffer": f"student_code,offering_code\n{sample.p1.code},{sample.c3.code}\n".encode(),
        })
        registrar.get_by_role("button", name="Preview enrollments").click()
        expect(registrar.get_by_role("table", name="Proposed enrollments")).to_be_visible()
        assert registrar.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        registrar.get_by_role("button", name="Confirm enrollment import").click()
        expect(registrar.get_by_role("heading", name="Enrollments imported")).to_be_visible()

        student = browser.new_page()
        student.goto(f"{live_server.url}/login/")
        student.get_by_label("Username").fill(sample.s1.username)
        student.get_by_label("Password").fill(sample.password)
        student.get_by_role("button", name="Sign in").click()
        student.get_by_role("link", name="My transcript").click()
        with student.expect_download() as download:
            student.get_by_role("link", name="Download transcript CSV").click()
        assert download.value.suggested_filename == "student-transcript.csv"
        assert sample.c3.code in download.value.path().read_text(encoding="utf-8-sig")
        browser.close()
