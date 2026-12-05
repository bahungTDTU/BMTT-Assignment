import os

import pytest
from django.contrib.sessions.models import Session
from django.db import connection
from django.test import Client
from django.urls import reverse
from django.utils.html import escape
from playwright.sync_api import expect, sync_playwright

from conftest import post
from urs.models import Audit, Event, Result, Student, User


def test_E3_ASG_04_logged_out_session_cannot_read_or_edit_profile(sample, sign, settings):
    profile = reverse("my_profile")
    contact = reverse("contact", args=[sample.p1.pk])
    sign_in = reverse("login")
    fields = {"email": "student@example.test", "phone": "", "address": "14 North Street"}
    original = sign(sample.s1)
    assert original.get(profile).status_code == 200
    cookie_name = settings.SESSION_COOKIE_NAME
    former_session = original.cookies[cookie_name].value

    assert post(original, reverse("logout")).url == sign_in
    assert not Session.objects.filter(session_key=former_session).exists()
    assert Audit.objects.filter(event=Event.LOGOUT, actor=sample.s1, result=Result.SUCCESS).count() == 1

    separate = Client(enforce_csrf_checks=True)
    assert separate.get(sign_in).status_code == 200
    separate.cookies[cookie_name] = former_session
    denied_read = separate.get(profile)
    assert denied_read.status_code == 302 and denied_read.url == sign_in
    assert not denied_read.wsgi_request.user.is_authenticated

    # The independent client has a valid CSRF token, so authentication decides this request.
    separate.cookies[cookie_name] = former_session
    denied_write = post(separate, contact, fields)
    assert denied_write.status_code == 302 and denied_write.url == sign_in
    assert not denied_write.wsgi_request.user.is_authenticated
    assert Student.objects.filter(pk=sample.p1.pk, address=sample.p1.address,
                                  email=sample.p1.email, phone=sample.p1.phone).exists()
    assert not Audit.objects.filter(event=Event.STUDENT_RECORD_CHANGED, target_id=sample.p1.pk).exists()

    fresh = sign(sample.s1)
    assert fresh.get(profile).status_code == 200
    separate.cookies[cookie_name] = former_session
    assert separate.get(profile).url == sign_in
    assert not Session.objects.filter(session_key=former_session).exists()


def test_E3_ASG_18_login_binds_benign_quoted_username_in_postgresql(sample, sign):
    username = "o'neil & sons"
    lookups = []

    def observe(execute, sql, params, many, context):
        if params and username in params and 'FROM "urs_user"' in sql:
            lookups.append(username not in sql)
        return execute(sql, params, many, context)

    assert connection.vendor == "postgresql"
    client = Client(enforce_csrf_checks=True)
    login = reverse("login")
    count = User.objects.count()
    assert client.get(login).status_code == 200
    with connection.execute_wrapper(observe):
        response = post(client, login, {"username": username, "password": sample.password})
    assert lookups == [True]
    assert response.status_code == 400 and b"Invalid username or password." in response.content
    assert b"Traceback" not in response.content and b"SELECT " not in response.content
    assert not response.wsgi_request.user.is_authenticated
    assert User.objects.count() == count and Session.objects.count() == 0
    failure = Audit.objects.get(event=Event.LOGIN_FAILURE)
    assert (failure.actor_id, failure.result, failure.reason) == (None, Result.FAILURE, "INVALID_CREDENTIALS")
    assert sign(sample.s1).get(reverse("my_profile")).status_code == 200


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
def test_E3_ASG_19_contact_address_is_encoded_in_profile_and_edit_forms(live_server, sample):
    address = '<em title="Directions">North & South</em>'
    contact = reverse("contact", args=[sample.p1.pk])
    registrar_edit = reverse("edit_student", args=[sample.p1.pk])
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        for actor, editor in ((sample.s1, contact), (sample.registrar, registrar_edit)):
            page = browser.new_page()
            page.goto(f"{live_server.url}{reverse('login')}")
            page.get_by_label("Username").fill(actor.username)
            page.get_by_label("Password").fill(sample.password)
            page.get_by_role("button", name="Sign in").click()
            edit_response = page.goto(f"{live_server.url}{editor}")
            assert edit_response.status == 200
            if actor == sample.s1:
                for value in ("14 North Street", address):
                    page.get_by_label("Address").fill(value)
                    page.get_by_role("button", name="Save contact information").click()
                    display = page.locator('[data-field="address"]')
                    expect(display).to_have_text(value)
                    expect(display.locator("em")).to_have_count(0)
                    expect(page.get_by_role("heading", name="My profile")).to_be_visible()
                    profile_response = page.reload()
                    assert escape(value) in profile_response.text()
                    expect(display).to_have_text(value)
                    expect(display.locator("em")).to_have_count(0)
                    edit_response = page.goto(f"{live_server.url}{editor}")
            assert edit_response.status == 200
            assert escape(address) in edit_response.text()
            expect(page.get_by_label("Address")).to_have_value(address)
            expect(page.locator('em[title="Directions"]')).to_have_count(0)
            page.close()
        browser.close()
    assert Student.objects.filter(pk=sample.p1.pk, address=address).exists()
