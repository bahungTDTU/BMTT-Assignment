from datetime import UTC, datetime, timedelta
from io import StringIO
from secrets import token_urlsafe
from uuid import UUID

import pytest
from django.contrib.sessions.models import Session
from django.core.management import CommandError, call_command
from django.db import OperationalError
from django.test import Client
from django.urls import reverse

from conftest import post
from urs import session_lifecycle
from urs.models import Audit, CatalogCourse, Event, Result, Role


@pytest.fixture
def session_clock(settings, monkeypatch):
    settings.SESSION_COOKIE_AGE = 90
    settings.URS_SESSION_ABSOLUTE_SECONDS = 240
    settings.URS_SESSION_TOUCH_SECONDS = 30
    initial = session_lifecycle.now_seconds()
    clock = [initial]
    monkeypatch.setattr(session_lifecycle, "now_seconds", lambda: clock[0])

    def advance(seconds):
        clock[0] += seconds

    return advance


def test_E_ID_09_idle_expiry_flushes_server_session_and_allows_fresh_login(sample, sign, session_clock):
    client = sign(sample.s1)
    key = client.session.session_key
    session_clock(90)
    expired = client.get(reverse("my_profile"))
    assert expired.status_code == 302 and expired.url == reverse("login")
    assert not Session.objects.filter(session_key=key).exists()
    assert client.get(reverse("login")).status_code == 200
    assert post(client, reverse("login"), {"username": sample.s1.username,
                                          "password": sample.password}).status_code == 302
    assert client.get(reverse("my_profile")).status_code == 200


def test_E_ID_09_absolute_expiry_survives_activity_and_role_switch(sample, sign, session_clock):
    client = sign(sample.multi)
    started = client.session[session_lifecycle.STARTED]
    for _ in range(3):
        session_clock(75)
        assert post(client, reverse("select_role"), {"role": Role.LECTURER}).status_code == 302
        assert client.get(reverse("account_sessions")).status_code == 200
    assert client.session[session_lifecycle.STARTED] == started
    assert client.session[session_lifecycle.ACTIVITY] > started
    session_clock(15)
    assert client.get(reverse("login")).status_code == 200
    assert client.get(reverse("courses")).url == reverse("login")


def test_E_ID_09_revoke_self_preserves_current_and_does_not_target_another_account(sample, sign):
    current, other, unrelated = sign(sample.s1), sign(sample.s1), sign(sample.s2)
    url = reverse("account_sessions")
    old_key = current.session.session_key
    page = current.get(url)
    assert b"Last recorded activity (UTC)" in page.content
    assert old_key.encode() not in page.content
    assert current.post(url).status_code == 403
    assert post(current, url, {"user_id": sample.s2.pk}).status_code == 400
    assert other.get(reverse("my_profile")).status_code == 200

    response = post(current, url)
    assert response.status_code == 302 and response.url == url
    assert current.session.session_key != old_key
    assert current.get(reverse("my_profile")).status_code == 200
    assert other.get(reverse("my_profile")).url == reverse("login")
    assert unrelated.get(reverse("my_profile")).status_code == 200
    event = Audit.objects.get(event=Event.SESSIONS_REVOKED)
    assert (event.actor_id, event.target_id, str(event.correlation_id)) == (
        sample.s1.pk, sample.s1.pk, response["X-Request-ID"])


def test_E_ID_10_owner_recovery_resets_password_and_clears_sessions(sample, sign, monkeypatch):
    first, second = sign(sample.s1), sign(sample.s1)
    replacement = token_urlsafe(32)
    output = StringIO()
    monkeypatch.setattr("getpass.getpass", lambda prompt: replacement)
    call_command("recover_account", sample.s1.username, stdout=output)
    assert replacement not in output.getvalue()
    assert first.get(reverse("my_profile")).url == reverse("login")
    assert second.get(reverse("my_profile")).url == reverse("login")
    assert post(first, reverse("login"), {"username": sample.s1.username,
                                         "password": sample.password}).status_code == 400
    assert post(first, reverse("login"), {"username": sample.s1.username,
                                         "password": replacement}).status_code == 302
    event = Audit.objects.get(event=Event.ACCOUNT_RECOVERED)
    assert (event.actor_id, event.target_id, event.reason, event.correlation_id) == (
        None, sample.s1.pk, "TRUSTED_RECOVERY", None)
    assert replacement not in repr(list(Audit.objects.values()))


def test_E_ID_10_recovery_rejects_disabled_user_and_runtime_connection(sample, monkeypatch, setup_cursor):
    def no_prompt(prompt):
        pytest.fail("Ineligible recovery reached the password prompt")

    monkeypatch.setattr("getpass.getpass", no_prompt)
    with pytest.raises(CommandError, match="enabled account"):
        call_command("recover_account", sample.disabled.username)
    setup_cursor.execute("SET LOCAL ROLE urs_app")
    try:
        with pytest.raises(CommandError, match="trusted urs_owner"):
            call_command("recover_account", sample.s1.username)
    finally:
        setup_cursor.execute("RESET ROLE")
    assert not Audit.objects.filter(event=Event.ACCOUNT_RECOVERED).exists()


def test_E_ID_10_recovery_is_atomic_if_audit_storage_fails(sample, sign, monkeypatch):
    client = sign(sample.s1)
    replacement = token_urlsafe(32)
    monkeypatch.setattr("getpass.getpass", lambda prompt: replacement)

    def fail_audit(**kwargs):
        raise OperationalError("synthetic audit write failure")

    with monkeypatch.context() as patch:
        patch.setattr(Audit.objects, "create", fail_audit)
        with pytest.raises(OperationalError, match="synthetic audit write failure"):
            call_command("recover_account", sample.s1.username)
    sample.s1.refresh_from_db()
    assert sample.s1.check_password(sample.password)
    assert sample.s1.auth_epoch == 0
    assert client.get(reverse("my_profile")).status_code == 200


def test_E_AUD_05_date_actor_event_filters_and_pages_remain_stable(sample, sign):
    when = datetime(2026, 11, 2, 23, 59, 59, 999999, UTC)
    entries = Audit.objects.bulk_create([
        Audit(actor=sample.s1, event=Event.ROLE_SWITCHED, target="session",
              target_id=sample.s1.pk, result=Result.SUCCESS)
        for _ in range(24)
    ])
    Audit.objects.filter(pk__in=[item.pk for item in entries]).update(occurred_at=when)
    outside = Audit.objects.create(actor=sample.s1, event=Event.ROLE_SWITCHED, target="session",
                                   result=Result.SUCCESS)
    Audit.objects.filter(pk=outside.pk).update(occurred_at=when + timedelta(microseconds=1))
    auditor = sign(sample.auditor)
    path = reverse("audit_log")
    filters = {"actor": sample.s1.pk, "event": Event.ROLE_SWITCHED, "result": Result.SUCCESS,
               "from_date": "2026-11-02", "to_date": "2026-11-02"}
    page = auditor.get(path, filters)
    assert page.status_code == 200 and page.context["page"].paginator.count == 24
    assert [item.pk for item in page.context["page"]] == [item.pk for item in entries[:3:-1]]
    newer = Audit.objects.create(actor=sample.s1, event=Event.ROLE_SWITCHED, target="session",
                                 result=Result.SUCCESS)
    Audit.objects.filter(pk=newer.pk).update(occurred_at=when)
    next_page = auditor.get(f'{path}?{page.context["query"]}&page=2')
    assert [item.pk for item in next_page.context["page"]] == [item.pk for item in entries[3::-1]]
    assert auditor.get(path, {**filters, "from_date": "2026-11-03"}).status_code == 400
    assert auditor.get(path, {"through": "invalid"}).status_code == 400
    assert sign(sample.registrar).get(path, filters).status_code == 403
    assert sign(sample.admin).get(reverse("policy")).status_code == 403
    assert auditor.get(reverse("policy")).status_code == 200


def test_E_AUD_07_correlation_is_server_generated_and_event_details_are_scoped(sample, sign):
    client = Client(enforce_csrf_checks=True)
    supplied = "11111111-1111-4111-8111-111111111111"
    client.get(reverse("login"))
    login = client.post(reverse("login"), {"username": sample.s1.username, "password": sample.password},
                        HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value, HTTP_X_REQUEST_ID=supplied)
    assert login.status_code == 302
    correlation = login["X-Request-ID"]
    assert UUID(correlation).version == 4 and correlation != supplied
    event = Audit.objects.get(correlation_id=correlation)
    assert event.event == Event.LOGIN_SUCCESS
    path = reverse("audit_detail", args=[event.pk])
    auditor = sign(sample.auditor)
    result = auditor.get(reverse("audit_log"), {"request_id": correlation})
    assert [item.pk for item in result.context["page"]] == [event.pk]
    page = auditor.get(path)
    assert correlation.encode() in page.content
    assert b"Authentication and sessions" in page.content
    for private in (sample.password, client.session.session_key, "8.25", sample.p1.full_name):
        assert private.encode() not in page.content
    assert client.get(path).status_code == 403
    assert sign(sample.admin).get(path).status_code == 403
    assert post(auditor, path).status_code == 405
    legacy = Audit.objects.create(event=Event.LOGOUT, target="session", result=Result.SUCCESS)
    assert auditor.get(reverse("audit_detail", args=[legacy.pk])).status_code == 200
    response = post(client, reverse("logout"))
    assert Audit.objects.get(correlation_id=response["X-Request-ID"]).event == Event.LOGOUT


def test_E_AUD_07_catalog_audits_only_committed_changes_and_keeps_titles_private(sample, sign, monkeypatch):
    title = "Synthetic lab title"
    for _ in range(2):
        call_command("manage_catalog", "catalog", "LAB10", title, stdout=StringIO())
    record = CatalogCourse.objects.get(code="LAB10")
    event = Audit.objects.get(event=Event.CATALOG_PROVISIONED)
    assert (event.target, event.target_id, event.actor_id, event.reason, event.correlation_id) == (
        "catalog", record.pk, None, "CATALOG_SAVED", None)
    page = sign(sample.auditor).get(reverse("audit_detail", args=[event.pk]))
    assert b"Trusted provisioning" in page.content
    assert title.encode() not in page.content

    def fail_audit(**kwargs):
        raise OperationalError("synthetic audit write failure")

    monkeypatch.setattr(Audit.objects, "create", fail_audit)
    with pytest.raises(OperationalError, match="synthetic audit write failure"):
        call_command("manage_catalog", "catalog", "LAB10", "Replacement title", stdout=StringIO())
    record.refresh_from_db()
    assert record.title == title
