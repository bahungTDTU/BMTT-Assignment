from datetime import UTC, datetime, timedelta
from io import StringIO

import pytest
from django.contrib.sessions.models import Session
from django.core.management import CommandError, call_command
from django.db import transaction
from django.test import Client, RequestFactory
from django.urls import reverse

from conftest import post
from urs import login_throttle
from urs.http import account_state
from urs.models import Audit, Event, LoginAttemptWindow, Result, User


def url(name, account):
    return reverse(name, args=[account.pk])


def password_form(old, new):
    return {"old_password": old, "new_password1": new, "new_password2": new}


def test_T44_login_identity_quota_gives_generic_429_and_audit(sample, settings, monkeypatch):
    settings.URS_LOGIN_IDENTITY_LIMIT = 2
    # Fixed clock: the quota window must not roll over mid-test.
    now = datetime(2026, 12, 4, 10, 0, 15, tzinfo=UTC)
    monkeypatch.setattr(login_throttle.timezone, "now", lambda: now)
    for username in [sample.s1.username, "unrecognized-account"]:
        client = Client()
        accepts = {"username": username, "password": "invalid-password"}
        for _ in range(2):
            assert client.post(reverse("login"), accepts).status_code == 400
        response = client.post(reverse("login"), accepts)
        assert response.status_code == 429
        assert 1 <= int(response.headers["Retry-After"]) <= 300
        assert b"Too many sign-in attempts" in response.content and username.encode() not in response.content
        assert "_auth_user_id" not in client.session
    assert Audit.objects.filter(event=Event.LOGIN_FAILURE, result=Result.FAILURE,
                                reason="RATE_LIMITED", actor=None).count() == 2
    assert LoginAttemptWindow.objects.count() == 3


def test_T45_source_quota_resets_and_expired_state_can_be_pruned(sample, settings, monkeypatch):
    settings.URS_LOGIN_SOURCE_LIMIT = 2
    now = datetime(2026, 12, 4, 10, 0, 15, tzinfo=UTC)
    monkeypatch.setattr(login_throttle.timezone, "now", lambda: now)
    client = Client()
    for username in ["one", "two"]:
        assert client.post(reverse("login"), {"username": username, "password": "wrong"}).status_code == 400
    profile = {"username": sample.s1.username, "password": sample.password}
    limited = client.post(reverse("login"), profile, HTTP_X_FORWARDED_FOR="192.0.2.1")
    assert limited.status_code == 429
    assert limited.headers["Retry-After"] == "285"
    now += timedelta(minutes=5)
    assert client.post(reverse("login"), profile).status_code == 302
    call_command("prune_auth_state")
    assert LoginAttemptWindow.objects.count() == 2
    assert LoginAttemptWindow.objects.filter(expires_at__lte=now).count() == 0


def test_T46_password_change_keeps_current_session_and_revokes_others(sample, sign):
    client = sign(sample.s1)
    old_key = client.session.session_key
    second = sign(sample.s1)
    new = sample.password + "-rotated"
    assert post(client, reverse("change_password"), password_form(sample.password, new)).status_code == 302
    assert client.session.session_key != old_key
    assert not Session.objects.filter(session_key=old_key).exists()
    assert client.get(reverse("my_profile")).status_code == 200
    assert second.get(reverse("my_profile")).url == reverse("login")
    sample.s1.refresh_from_db()
    assert sample.s1.check_password(new) and not sample.s1.check_password(sample.password)
    event = Audit.objects.get(actor=sample.s1, event=Event.PASSWORD_CHANGED)
    assert event.target_id == sample.s1.pk and event.result == Result.SUCCESS


def test_T47_password_change_rejects_invalid_current_password(sample, sign):
    client = sign(sample.s1)
    new = sample.password + "-rotated"
    assert post(client, reverse("change_password"), password_form("wrong", new)).status_code == 400
    assert post(client, reverse("change_password"),
                password_form(sample.password, sample.password)).status_code == 400
    current = User.objects.get(pk=sample.s1.pk)
    assert current.password == sample.s1.password
    assert not Audit.objects.filter(actor=sample.s1, event=Event.PASSWORD_CHANGED).exists()


def test_T48_reenabling_account_does_not_restore_old_sessions(sample, sign):
    old = sign(sample.s1)
    admin = sign(sample.admin)
    assert post(admin, url("disable_account", sample.s1)).status_code == 302
    assert post(admin, url("enable_account", sample.s1)).status_code == 302
    assert old.get(reverse("my_profile")).url == reverse("login")
    assert sign(sample.s1).get(reverse("my_profile")).status_code == 200
    sample.s1.refresh_from_db()
    assert sample.s1.auth_epoch == 1 and sample.s1.is_active
    assert Audit.objects.filter(actor=sample.admin, target_id=sample.s1.pk,
                                event=Event.USER_ENABLED).exists()


def test_T49_reenabling_an_account_requires_administrator(sample, sign):
    client = sign(sample.registrar)
    response = post(client, url("enable_account", sample.disabled))
    assert response.status_code == 403
    sample.disabled.refresh_from_db()
    assert not sample.disabled.is_active
    assert not Audit.objects.filter(target_id=sample.disabled.pk, event=Event.USER_ENABLED).exists()


def test_T50_authenticated_write_rechecks_session_after_lock(sample, sign):
    client = sign(sample.s1)
    request = RequestFactory().post(reverse("change_password"))
    request.user = User.objects.get(pk=sample.s1.pk)
    request.session = client.session
    User.objects.filter(pk=sample.s1.pk).update(auth_epoch=1)
    with transaction.atomic():
        assert not account_state(request, [sample.s1.pk])
    assert "_auth_user_id" not in request.session


def test_T51_search_stays_in_scoped_queryset_and_validates_length(sample, sign):
    registrar = sign(sample.registrar)
    response = registrar.get(reverse("registrar_grades"), {"q": "DB201"})
    assert response.status_code == 200
    assert b"7.50" in response.content and b"8.25" not in response.content
    lecturer = sign(sample.l1)
    roster = reverse("roster", args=[sample.c1.pk])
    response = lecturer.get(roster, {"q": "Robin"})
    assert b"Robin Example" in response.content and b"7.50" not in response.content
    assert lecturer.get(roster, {"q": "a" * 81}).status_code == 400


def test_T53_operator_maintains_catalog_and_lecturer_scope(sample, sign):
    output = StringIO()
    call_command("manage_catalog", "course", "SE305", "Secure Engineering", stdout=output)
    call_command("manage_catalog", "assign", "SE305", sample.l1.username, stdout=output)
    with pytest.raises(CommandError, match="enabled Lecturer"):
        call_command("manage_catalog", "assign", "SE305", sample.s1.username, stdout=output)
    lecturer = sign(sample.l1)
    assert b"Secure Engineering" in lecturer.get(reverse("courses")).content
    call_command("manage_catalog", "unassign", "SE305", sample.l1.username, stdout=output)
    assert b"Secure Engineering" not in lecturer.get(reverse("courses")).content
    assert b"Secure Engineering" not in sign(sample.l2).get(reverse("courses")).content
