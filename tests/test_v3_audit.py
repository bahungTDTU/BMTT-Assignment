import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event as ThreadEvent
from uuid import uuid4

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, NoEncryption, PrivateFormat, PublicFormat
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import close_old_connections, transaction
from django.urls import reverse
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from conftest import post
from urs import audit_checkpoint
from urs.models import Audit, Event, Result


@pytest.mark.django_db(transaction=True)
def test_E3_AUD_01_checkpoint_cli_verifies_detects_mutation_and_deletion(tmp_path, capsys):
    key = Ed25519PrivateKey.generate()
    private = tmp_path / "operator.pem"
    public = tmp_path / "trusted.pem"
    checkpoint = tmp_path / "checkpoint.json"
    private.write_bytes(key.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))
    public.write_bytes(key.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo))
    first = Audit.objects.create(event=Event.LOGIN_FAILURE, target="session", result=Result.FAILURE)
    second = Audit.objects.create(event=Event.LOGOUT, target="session", result=Result.SUCCESS)

    call_command("audit_checkpoint", "create", str(checkpoint), "--private-key", str(private))
    receipt = re.search(r"Checkpoint ID: ([0-9a-f]{64})\.", capsys.readouterr().out).group(1)
    args = ("verify", str(checkpoint), "--public-key", str(public), "--expected-id", receipt)
    call_command("audit_checkpoint", *args)
    assert "Intact: 2. Changed: 0. Missing: 0. Uncheckpointed: 0." in capsys.readouterr().out

    # A disposable owner connection models changed and missing covered database rows.
    Audit.objects.filter(pk=first.pk).update(reason="SYNTHETIC_CHANGE")
    second.delete()
    Audit.objects.create(event=Event.LOGIN_SUCCESS, target="session", result=Result.SUCCESS)
    with pytest.raises(CommandError, match="did not match"):
        call_command("audit_checkpoint", *args)
    output = capsys.readouterr().out
    assert "Intact: 0. Changed: 1. Missing: 1. Uncheckpointed: 1." in output
    assert "SYNTHETIC_CHANGE" not in output and "SYNTHETIC_CHANGE" not in checkpoint.read_text()


def test_E3_AUD_02_wrong_key_changed_signature_and_stale_receipt_are_rejected():
    key = Ed25519PrivateKey.generate()
    data, receipt = audit_checkpoint.sign_checkpoint(key, [[1, "0" * 64]])
    assert audit_checkpoint.trusted_rows(key.public_key(), data, receipt) == {1: "0" * 64}
    other_key = Ed25519PrivateKey.generate().public_key()
    with pytest.raises(ValueError, match="signature"):
        audit_checkpoint.trusted_rows(other_key, data, receipt)
    with pytest.raises(ValueError, match="receipt"):
        audit_checkpoint.trusted_rows(key.public_key(), data, "0" * 64)
    envelope = json.loads(data)
    envelope["signature"] = "00" * 64
    with pytest.raises(ValueError, match="signature"):
        audit_checkpoint.trusted_rows(key.public_key(), audit_checkpoint.canonical(envelope), receipt)
    bad_order, bad_receipt = audit_checkpoint.sign_checkpoint(key, [[2, "0" * 64], [1, "0" * 64]])
    with pytest.raises(ValueError, match="canonical order"):
        audit_checkpoint.trusted_rows(key.public_key(), bad_order, bad_receipt)


@pytest.mark.django_db(transaction=True)
def test_E3_AUD_03_late_commit_below_highest_covered_id_is_uncheckpointed():
    inserted = ThreadEvent()
    commit = ThreadEvent()

    def delayed_insert():
        close_old_connections()
        try:
            with transaction.atomic():
                pending = Audit.objects.create(event=Event.LOGOUT, target="session", result=Result.SUCCESS)
                inserted.set()
                assert commit.wait(timeout=10)
                return pending.pk
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=1) as executor:
        previous = executor.submit(delayed_insert)
        try:
            assert inserted.wait(timeout=8)
            covered = Audit.objects.create(event=Event.LOGIN_SUCCESS, target="session", result=Result.SUCCESS)
            entries = audit_checkpoint.snapshot()
            assert [entry[0] for entry in entries] == [covered.pk]
        finally:
            commit.set()
        assert previous.result(timeout=8) < covered.pk
    assert audit_checkpoint.compare_rows(dict(entries), audit_checkpoint.snapshot()) == audit_checkpoint.Verification(
        intact=1, changed=0, missing=0, uncheckpointed=1,
    )


def test_E3_AUD_04_activity_uses_bounded_utc_filters_and_stays_read_only(sample, sign, monkeypatch):
    now = timezone.now()
    monkeypatch.setattr(timezone, "now", lambda: now)
    for hours in (0, 1, 2, 3, 24, 24.1):
        item = Audit.objects.create(event=Event.LOGIN_FAILURE, target="session", result=Result.FAILURE)
        Audit.objects.filter(pk=item.pk).update(occurred_at=now - timedelta(hours=hours))
    record = Audit.objects.create(event=Event.GRADE_UPDATED, target="grade", target_id=sample.g1.pk,
                                  result=Result.SUCCESS)
    page = reverse("audit_indicators")
    for user in (sample.s1, sample.l1, sample.registrar, sample.admin):
        response = sign(user).get(page)
        assert response.status_code == 403 and b"Failed sign-ins" not in response.content
    auditor = sign(sample.auditor)
    response = auditor.get(page)
    assert response.status_code == 200
    assert any(row["label"] == "Failed sign-ins" and row["count"] == 5 and row["signal"]
               for row in response.context["indicators"])
    assert len(response.context["trend"]) == 7 and b"8.25" not in response.content
    failures = auditor.get(reverse("audit_log"), {"window": "24h", "signal": "sign_ins"})
    assert failures.status_code == 200
    assert failures.context["page"].paginator.count == 5
    assert record.pk not in [item.pk for item in failures.context["page"]]
    assert auditor.get(reverse("audit_log"), {"window": "24h", "signal": "unexpected"}).status_code == 400
    assert post(auditor, page).status_code == 405


def test_E3_AUD_05_request_timeline_contains_only_events_with_the_same_request_id(sample, sign):
    request_id = uuid4()
    first = Audit.objects.create(event=Event.MFA_CHANGED, target="user", result=Result.SUCCESS,
                                 correlation_id=request_id)
    related = Audit.objects.create(event=Event.STEP_UP, target="user", result=Result.SUCCESS,
                                   correlation_id=request_id)
    Audit.objects.create(event=Event.LOGOUT, target="session", result=Result.SUCCESS, correlation_id=uuid4())
    path = reverse("audit_detail", args=[first.pk])
    detail = sign(sample.auditor).get(path)
    assert detail.status_code == 200
    assert [row.pk for row in detail.context["timeline"]] == [first.pk, related.pk]
    assert str(request_id).encode() in detail.content
    assert sign(sample.admin).get(path).status_code == 403


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
def test_E3_AUD_06_auditor_mobile_activity_links_to_filtered_history(live_server, sample):
    Audit.objects.create(event=Event.LOGIN_FAILURE, target="session", result=Result.FAILURE)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        page = browser.new_page(viewport={"width": 375, "height": 800})
        page.goto(f"{live_server.url}/login/")
        page.get_by_label("Username").fill(sample.auditor.username)
        page.get_by_label("Password").fill(sample.password)
        page.get_by_role("button", name="Sign in").click()
        page.get_by_role("button", name="Workspace menu").click()
        page.get_by_role("link", name="Security activity").click()
        indicator_table = page.get_by_role("region", name="Security indicators")
        indicator_table.focus()
        expect(indicator_table).to_be_focused()
        expect(page.get_by_role("region", name="Audit volume trend").get_by_role("row")).to_have_count(8)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.get_by_role("link", name="Failed sign-ins").click()
        expect(page.get_by_role("heading", name="Audit history")).to_be_visible()
        expect(page.get_by_role("link", name="Login failed")).to_have_count(1)
        browser.close()
