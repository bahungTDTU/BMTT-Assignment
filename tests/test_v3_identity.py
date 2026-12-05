import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from threading import Barrier

import pyotp
import pytest
from cryptography.fernet import Fernet
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.db import close_old_connections
from django.test import Client
from django.urls import reverse
from playwright.sync_api import expect, sync_playwright

from conftest import post
from urs import identity, session_lifecycle
from urs.models import Audit, Event, IdentityChallenge, Membership, RecoveryCode, Role, TotpFactor, TrackedSession, User


@pytest.fixture
def clock(monkeypatch, settings):
    settings.URS_MFA_ACTIVE_KEY = "test-key"
    settings.URS_MFA_KEYS = json.dumps({"test-key": Fernet.generate_key().decode("ascii")})
    time = [session_lifecycle.now_seconds()]
    monkeypatch.setattr(session_lifecycle, "now_seconds", lambda: time[0])
    return time


@pytest.fixture
def enrolled(sample, clock):
    secret = pyotp.random_base32()
    key, ciphertext = identity.encrypt(sample.s1.pk, secret)
    factor = TotpFactor.objects.create(user=sample.s1, key_id=key, ciphertext=ciphertext, last_step=0)
    return factor, secret


def code_at(secret, clock):
    return pyotp.TOTP(secret).at(datetime.fromtimestamp(clock[0], UTC))


def password_step(sample):
    client = Client(enforce_csrf_checks=True)
    assert client.get(reverse("login")).status_code == 200
    assert post(client, reverse("login"), {"username": sample.s1.username, "password": sample.password}
                ).url == reverse("factor_login")
    return client


def factor_step(client, code):
    return post(client, reverse("factor_login"), {"code": code})


def verify_identity(client, password, code):
    return post(client, reverse("step_up"), {"password": password, "code": code})


def race_codes(clients, code):
    barrier = Barrier(len(clients))

    def send(client):
        close_old_connections()
        try:
            barrier.wait(timeout=8)
            return factor_step(client, code).status_code
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=len(clients)) as executor:
        return sorted(executor.map(send, clients))


def test_E3_ID_01_unenrolled_sign_in_creates_session_inventory(sample, sign, clock):
    client = sign(sample.s1)
    assert client.get(reverse("my_profile")).status_code == 200
    assert TrackedSession.objects.filter(user=sample.s1, pk=client.session[session_lifecycle.INVENTORY]).exists()


def test_E3_ID_02_enrollment_rejects_invalid_code_and_expires(sample, sign, clock, settings):
    settings.URS_MFA_ENROLL_SECONDS = 40
    client = sign(sample.s1)
    assert post(client, reverse("factor_start")).url == reverse("factor_enroll")
    pending = IdentityChallenge.objects.get(user=sample.s1)
    assert identity.secret_for(pending) not in pending.ciphertext
    assert post(client, reverse("factor_enroll"), {"code": "invalid"}).status_code == 400
    assert not TotpFactor.objects.filter(user=sample.s1).exists()
    clock[0] += 41
    assert client.get(reverse("factor_enroll")).url == reverse("account_security")
    assert post(client, reverse("factor_enroll"), {"code": code_at(identity.secret_for(pending), clock)}
                ).url == reverse("account_security")


def test_E3_ID_03_pending_login_has_no_authenticated_role(sample, enrolled):
    client = password_step(sample)
    assert "_auth_user_id" not in client.session and "active_role" not in client.session
    assert not Audit.objects.filter(event=Event.LOGIN_SUCCESS).exists()
    assert client.get(reverse("my_profile")).url == reverse("login")
    assert post(client, reverse("select_role"), {"role": "STUDENT"}).url == reverse("login")
    assert not TrackedSession.objects.exists()


def test_E3_ID_04_valid_second_factor_rotates_cookie_and_expired_challenge_fails(sample, enrolled, clock, settings):
    _, secret = enrolled
    client = password_step(sample)
    assert factor_step(client, "invalid").status_code == 400
    assert "_auth_user_id" not in client.session
    clock[0] += settings.URS_MFA_LOGIN_SECONDS + 1
    assert factor_step(client, code_at(secret, clock)).url == reverse("login")
    client = password_step(sample)
    pending_key = client.session.session_key
    assert factor_step(client, code_at(secret, clock)).url == reverse("dashboard")
    assert not Session.objects.filter(session_key=pending_key).exists()
    assert client.get(reverse("my_profile")).status_code == 200


@pytest.mark.django_db(transaction=True)
def test_E3_ID_05_concurrent_totp_accepts_only_one_use(sample, enrolled, clock):
    _, secret = enrolled
    clients = [password_step(sample), password_step(sample)]
    assert race_codes(clients, code_at(secret, clock)) == [302, 400]
    assert TrackedSession.objects.filter(user=sample.s1).count() == 1


@pytest.mark.django_db(transaction=True)
def test_E3_ID_06_concurrent_recovery_is_single_use_and_replacement_expires_old_codes(sample, enrolled):
    factor, _ = enrolled
    used, unused, *_ = identity.replace_recovery_codes(factor)
    assert not RecoveryCode.objects.filter(verifier=used).exists()
    clients = [password_step(sample), password_step(sample)]
    assert race_codes(clients, used) == [302, 400]
    current = next(client for client in clients if client.session.get("_auth_user_id"))
    assert post(current, reverse("factor_codes")).status_code == 200
    assert factor_step(password_step(sample), unused).status_code == 400
    assert RecoveryCode.objects.filter(factor=factor).count() == 8


def test_E3_ID_07_factor_change_revokes_sessions_and_pending_login(sample, enrolled, clock):
    _, secret = enrolled
    current = password_step(sample)
    assert factor_step(current, code_at(secret, clock)).url == reverse("dashboard")
    clock[0] += 31
    other = password_step(sample)
    assert factor_step(other, code_at(secret, clock)).url == reverse("dashboard")
    pending = password_step(sample)
    assert post(current, reverse("factor_disable")).url == reverse("account_security")
    assert other.get(reverse("my_profile")).url == reverse("login")
    assert factor_step(pending, "invalid").url == reverse("login")
    assert current.get(reverse("my_profile")).status_code == 200
    assert not TotpFactor.objects.filter(user=sample.s1).exists()


def test_E3_ID_07_trusted_rotation_and_replacement_keep_second_factor_required(
    sample, enrolled, clock, settings, monkeypatch, capsys,
):
    factor, secret = enrolled
    current = password_step(sample)
    assert factor_step(current, code_at(secret, clock)).status_code == 302
    keyring = json.loads(settings.URS_MFA_KEYS)
    keyring["replacement-key"] = Fernet.generate_key().decode("ascii")
    settings.URS_MFA_KEYS = json.dumps(keyring)
    settings.URS_MFA_ACTIVE_KEY = "replacement-key"
    call_command("manage_factor", "rotate", sample.s1.username)
    factor.refresh_from_db()
    assert factor.key_id == "replacement-key" and identity.secret_for(factor) == secret
    assert current.get(reverse("my_profile")).status_code == 200

    replacement = pyotp.random_base32()
    answers = iter((replacement, code_at(replacement, clock)))
    monkeypatch.setattr("urs.management.commands.manage_factor.getpass.getpass", lambda prompt: next(answers))
    call_command("manage_factor", "recover", sample.s1.username)
    assert replacement not in capsys.readouterr().out
    assert current.get(reverse("my_profile")).url == reverse("login")
    clock[0] += 31
    fresh = password_step(sample)
    assert factor_step(fresh, code_at(replacement, clock)).url == reverse("dashboard")
    assert Audit.objects.filter(event=Event.MFA_RECOVERED, reason="TRUSTED_RECOVERY").exists()


@pytest.mark.parametrize("key_config", ["missing", "wrong"])
def test_E3_ID_08_unavailable_encryption_fails_closed(sample, enrolled, clock, settings, key_config):
    factor, secret = enrolled
    assert secret not in factor.ciphertext
    settings.URS_MFA_KEYS = json.dumps({"test-key": Fernet.generate_key().decode("ascii")}
                                       if key_config == "wrong" else {})
    client = password_step(sample)
    assert factor_step(client, code_at(secret, clock)).status_code == 400
    assert not TrackedSession.objects.exists()
    assert TotpFactor.objects.filter(user=sample.s1).exists()


def test_E3_ID_09_session_inventory_hides_bearer_and_rejects_cross_account(sample, sign):
    current, other, unrelated = sign(sample.s1), sign(sample.s1), sign(sample.s2)
    foreign = unrelated.session[session_lifecycle.INVENTORY]
    own = other.session[session_lifecycle.INVENTORY]
    page = current.get(reverse("account_sessions"))
    assert own.encode() in page.content and foreign.encode() not in page.content
    assert other.session.session_key.encode() not in page.content
    assert post(current, reverse("revoke_session", args=[foreign])).status_code == 404
    assert unrelated.get(reverse("my_profile")).status_code == 200


def test_E3_ID_10_single_and_bulk_revocation_preserve_current_session(sample, sign):
    current, other, last = sign(sample.s1), sign(sample.s1), sign(sample.s1)
    target = other.session[session_lifecycle.INVENTORY]
    revoke = reverse("revoke_session", args=[target])
    assert current.get(revoke).status_code == 405
    assert current.post(revoke).status_code == 403
    assert post(current, revoke).url == reverse("account_sessions")
    assert other.get(reverse("my_profile")).url == reverse("login")
    assert last.get(reverse("my_profile")).status_code == 200
    assert post(current, reverse("account_sessions")).url == reverse("account_sessions")
    assert last.get(reverse("my_profile")).url == reverse("login")
    assert current.get(reverse("my_profile")).status_code == 200


def test_E3_ID_11_step_up_expires_and_requires_password_and_factor(sample, enrolled, clock):
    _, secret = enrolled
    client = password_step(sample)
    assert factor_step(client, code_at(secret, clock)).url == reverse("dashboard")
    clock[0] += 301
    assert post(client, reverse("factor_disable")).url == reverse("step_up")
    assert client.post(reverse("step_up")).status_code == 403
    assert verify_identity(client, "incorrect", code_at(secret, clock)).status_code == 400
    assert verify_identity(client, sample.password, "invalid").status_code == 400
    assert verify_identity(client, sample.password, code_at(secret, clock)).url == reverse("account_security")
    User.objects.filter(pk=sample.s1.pk).update(is_active=False)
    assert post(client, reverse("factor_disable")).url == reverse("login")
    assert TotpFactor.objects.filter(user=sample.s1).exists()


def test_E3_ID_11_step_up_for_a_removed_role_no_longer_authorizes_changes(sample, sign, clock):
    client = sign(sample.s1)
    Membership.objects.filter(user=sample.s1, role_id=Role.STUDENT).delete()
    assert post(client, reverse("factor_start")).url == reverse("step_up")
    assert not IdentityChallenge.objects.filter(user=sample.s1).exists()


def test_E3_ID_12_legacy_session_without_inventory_requires_fresh_sign_in(sample, sign):
    client = sign(sample.s1)
    session = client.session
    session.pop(session_lifecycle.INVENTORY)
    session.save()
    assert client.get(reverse("my_profile")).url == reverse("login")
    assert sign(sample.s1).get(reverse("my_profile")).status_code == 200


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
def test_E3_ID_14_mobile_enrollment_has_labeled_code_and_no_recovery_redisplay(live_server, sample, clock):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        page = browser.new_page(viewport={"width": 375, "height": 800})
        page.goto(f"{live_server.url}/login/")
        page.get_by_label("Username").fill(sample.s1.username)
        page.get_by_label("Password").fill(sample.password)
        page.get_by_role("button", name="Sign in").click()
        page.goto(f"{live_server.url}{reverse('account_security')}")
        page.get_by_role("button", name="Set up authenticator").click()
        secret = page.get_by_test_id("setup-key").inner_text()
        field = page.get_by_label("Authenticator code")
        field.focus()
        expect(field).to_be_focused()
        field.fill(code_at(secret, clock))
        field.press("Enter")
        expect(page.get_by_role("heading", name="Save your recovery codes")).to_be_visible()
        codes = page.get_by_role("region", name="Recovery codes").locator("code")
        expect(codes).to_have_count(8)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.get_by_role("link", name="Done").click()
        expect(page.get_by_role("region", name="Recovery codes")).to_have_count(0)
        browser.close()
    assert TotpFactor.objects.filter(user=sample.s1).exists()
    assert Audit.objects.filter(event=Event.MFA_CHANGED, reason="FACTOR_ENABLED").exists()
