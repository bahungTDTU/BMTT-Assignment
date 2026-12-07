import os
import re
from pathlib import Path

import pytest
from django.contrib.auth import SESSION_KEY
from django.db import connection
from django.test import Client
from django.urls import reverse
from django.utils.html import escape
from playwright.sync_api import expect, sync_playwright

from conftest import post
from urs.models import Audit, Event, Student, User


DB_ERROR = re.compile(r"traceback|\bsql\b|syntax|psycopg|programmingerror", re.IGNORECASE)
MARKUP = [
    pytest.param("<script>alert('T19')</script>", id="script"),
    pytest.param("<img src=x onerror=alert('T19')>", id="image-onerror"),
    pytest.param("\"><svg onload=alert('T19')>", id="svg-onload"),
]
MARKUP_ELEMENTS = 'img[src="x"], img[onerror], svg[onload]'
SQL_INJECTION_USERNAMES = [
    "' OR '1'='1' --",
    "admin01'--",
    "' OR 1=1;--",
    "x'; DROP TABLE urs_user; --",
]
SQL_INJECTION_SEARCHES = ["' OR '1'='1", "%' --", "') OR 1=1 --"]


def test_T54_login_rejects_sql_injection_strings(sample, db):
    """Assignment T18 (login): SQL injection string entered in login.

    Preconditions: seeded accounts. Role: anonymous visitor. Action: submit
    classic SQL injection strings as the username, and as the password of a
    real account. Expected: generic HTTP 400, no session, no DB error text, no
    data change, the user table still exists, every attempt is audited and a
    valid login still works.
    """
    client = Client(enforce_csrf_checks=True)
    login = reverse("login")
    assert client.get(login).status_code == 200
    user_count = User.objects.count()
    attempts = [(username, sample.password) for username in SQL_INJECTION_USERNAMES]
    attempts.append((sample.s1.username, "' OR '1'='1"))

    for attempt, (username, password) in enumerate(attempts, start=1):
        bound = username.lower()
        lookups = []

        def observe(execute, sql, params, many, context):
            if 'FROM "urs_user"' in sql and params and bound in params:
                lookups.append(sql)
            return execute(sql, params, many, context)

        with connection.execute_wrapper(observe):
            response = post(client, login, {"username": username, "password": password})

        assert lookups and all(bound not in sql for sql in lookups)
        assert response.status_code == 400
        body = response.content.decode(response.charset)
        assert "Invalid username or password." in body
        assert DB_ERROR.search(body) is None
        assert SESSION_KEY not in client.session
        assert User.objects.count() == user_count
        assert Audit.objects.filter(event=Event.LOGIN_FAILURE, reason="INVALID_CREDENTIALS").count() == attempt

    with connection.cursor() as cursor:
        cursor.execute("SELECT to_regclass('public.urs_user') IS NOT NULL")
        assert cursor.fetchone() == (True,)
    assert post(client, login, {"username": sample.s1.username, "password": sample.password}).status_code == 302
    assert client.get(reverse("my_profile")).status_code == 200


def test_T55_search_rejects_sql_injection_strings_within_role_scope(sample, sign):
    """Assignment T18 (search): SQL injection string entered in search.

    Preconditions: students in two courses. Roles: Registrar, Lecturer,
    Administrator. Action: submit classic SQL injection strings as the search
    term on populated lists. Expected: HTTP 200, no DB error text and no rows,
    because the input is matched literally. Ordinary searches stay in role scope.
    """
    sample.p1.full_name = "Avery O'Neil"
    sample.p1.save(update_fields=["full_name"])
    registrar = sign(sample.registrar)
    lecturer = sign(sample.l2)
    admin = sign(sample.admin)
    roster = reverse("roster", args=[sample.c2.pk])
    for client, path in (
        (registrar, reverse("students")),
        (registrar, reverse("enrollments")),
        (lecturer, roster),
        (admin, reverse("accounts")),
    ):
        baseline = client.get(path)
        assert baseline.status_code == 200
        assert baseline.context["rows"]
        for term in (*SQL_INJECTION_SEARCHES, "O'Neil & Sons", "%", "_"):
            response = client.get(path, {"q": term})
            assert response.status_code == 200
            body = response.content.decode(response.charset)
            assert DB_ERROR.search(body) is None
            assert response.context["rows"] == []
            assert "No matching records." in body

    result = registrar.get(reverse("students"), {"q": "O'Neil"})
    assert result.status_code == 200
    assert [student.pk for student in result.context["page"].object_list] == [sample.p1.pk]
    result = lecturer.get(roster, {"q": "O'Neil"})
    assert result.status_code == 200
    assert result.context["rows"] == []
    result = lecturer.get(roster, {"q": "Example"})
    assert result.status_code == 200
    assert [row.student_id for row in result.context["page"].object_list] == [sample.p2.pk]


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("markup", MARKUP)
def test_T56_stored_script_input_does_not_execute(live_server, sample, markup, request):
    """Assignment T19: script input is stored and displayed but does not execute.

    Given an enrolled Student and an assigned Lecturer, the Student saves
    markup in Address and the Registrar saves it in Full name. The profile,
    records and roster show literal text with CSP and no markup elements or dialogs.
    """
    base = live_server.url
    student_id = sample.p1.pk
    evidence_dir = os.getenv("URS_BROWSER_EVIDENCE_DIR")
    destination = Path(evidence_dir) if evidence_dir else None
    if destination is not None:
        destination.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        dialogs = []

        def dismiss_dialog(dialog):
            dialogs.append(dialog.message)
            dialog.dismiss()

        def login(actor):
            page = browser.new_page(viewport={"width": 1160, "height": 750})
            page.on("dialog", dismiss_dialog)
            page.goto(base + reverse("login"))
            page.get_by_label("Username").fill(actor.username)
            page.get_by_label("Password").fill(sample.password)
            page.get_by_role("button", name="Sign in").click()
            return page

        def check_display(page, path, locator, label):
            response = page.goto(base + path)
            assert response.status == 200
            assert "default-src 'none'" in response.headers["content-security-policy"]
            expect(locator).to_be_visible()
            expect(locator).to_have_text(markup)
            expect(page.locator(MARKUP_ELEMENTS)).to_have_count(0)
            expect(page.locator("script", has_text="alert('T19')")).to_have_count(0)
            if destination is not None:
                page.screenshot(path=destination / f"T56-{request.node.callspec.id}-{label}.png")

        student = login(sample.s1)
        student.goto(base + reverse("contact", args=[student_id]))
        student.get_by_label("Address").fill(markup)
        student.get_by_role("button", name="Save contact information").click()
        check_display(student, reverse("my_profile"), student.locator('[data-field="address"]'), "profile")
        student.close()

        registrar = login(sample.registrar)
        registrar.goto(base + reverse("edit_student", args=[student_id]))
        registrar.get_by_label("Full name").fill(markup)
        registrar.get_by_role("button", name="Save record").click()
        check_display(registrar, reverse("students"), registrar.get_by_role("cell", name=markup, exact=True), "list")
        check_display(registrar, reverse("student_record", args=[student_id]),
                      registrar.get_by_role("heading", level=1), "record")
        registrar.close()

        lecturer = login(sample.l1)
        check_display(lecturer, reverse("roster", args=[sample.c1.pk]),
                      lecturer.get_by_role("cell", name=markup, exact=True), "roster")
        browser.close()
        assert dialogs == []

    assert Student.objects.filter(pk=student_id, address=markup, full_name=markup).exists()


@pytest.mark.parametrize("markup", MARKUP)
def test_T57_response_html_encodes_stored_script_input(sample, sign, markup):
    """Assignment T19 (server side): stored script input is HTML-encoded.

    An enrolled Student saves markup in Address and the Registrar saves it in
    Full name. The Student, Registrar, and assigned Lecturer receive encoded
    text in their profile, records and roster responses.
    """
    student = sign(sample.s1)
    registrar = sign(sample.registrar)
    lecturer = sign(sample.l1)
    profile = reverse("my_profile")
    student_id = sample.p1.pk
    contact = reverse("contact", args=[student_id])
    edit = reverse("edit_student", args=[student_id])
    listing = reverse("students")
    assert student.get(contact).status_code == 200
    assert post(student, contact, {"address": markup}).url == profile
    assert Student.objects.filter(pk=student_id, address=markup).exists()
    assert registrar.get(edit).status_code == 200
    assert post(registrar, edit, {
        "code": sample.p1.code, "full_name": markup, "program": sample.p1.program, "address": markup,
    }).url == listing
    assert Student.objects.filter(pk=student_id, address=markup, full_name=markup).exists()

    for client, path in (
        (student, profile),
        (registrar, listing),
        (registrar, reverse("student_record", args=[student_id])),
        (lecturer, reverse("roster", args=[sample.c1.pk])),
    ):
        response = client.get(path)
        assert response.status_code == 200
        html = response.content.decode(response.charset)
        assert escape(markup) in html
        assert markup not in html
