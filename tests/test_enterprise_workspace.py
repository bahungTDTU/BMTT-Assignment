import os
from datetime import timedelta
from pathlib import Path

import pytest
from django.urls import reverse
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from conftest import post
from urs.models import Audit, Event, Result, Role


@pytest.mark.parametrize(("actor", "expected"), [
    ("s1", {"Active enrollments": 1, "Recorded grades": 1}),
    ("s2", {"Active enrollments": 2, "Recorded grades": 1}),
    ("l1", {"Assigned courses": 1, "Active enrollments": 2, "Grades to record": 1}),
    ("l2", {"Assigned courses": 1, "Active enrollments": 1, "Grades to record": 0}),
    ("registrar", {"Student records": 2, "Active enrollments": 3, "Recorded grades": 2}),
    ("admin", {"Enabled accounts": 8, "Disabled accounts": 1, "Role memberships": 10}),
])
def test_E_AZ_13_dashboard_metrics_obey_record_and_role_scope(sample, sign, actor, expected):
    response = sign(getattr(sample, actor)).get(reverse("dashboard"))
    assert response.status_code == 200
    assert dict(response.context["metrics"]) == expected
    assert "no-store" in response["Cache-Control"]


def test_E_UX_01_auditor_summary_is_bounded_and_uses_event_metadata(sample, sign, monkeypatch):
    now = timezone.now()
    with monkeypatch.context() as scope:
        scope.setattr(timezone, "now", lambda: now - timedelta(hours=25))
        Audit.objects.create(event=Event.LOGIN_FAILURE, result=Result.FAILURE, target="session")
    Audit.objects.create(event=Event.LOGIN_FAILURE, result=Result.FAILURE, target="session")
    Audit.objects.create(event=Event.RECORD_ACCESS_DENIED, result=Result.DENIED, target="student")
    Audit.objects.create(event=Event.ROLE_ASSIGNED, result=Result.SUCCESS, target="user")

    response = sign(sample.auditor).get(reverse("dashboard"))
    assert response.status_code == 200
    assert dict(response.context["metrics"]) == {
        "Failed sign-ins": 1, "Denied actions": 1, "Role changes": 1,
    }
    assert response.context["summary_period"] == "Last 24 hours"
    assert b"8.25" not in response.content
    assert b"Accounts and roles" not in response.content


def test_E_UX_02_role_switch_changes_links_and_metrics(sample, sign):
    client = sign(sample.multi)
    assert client.get(reverse("dashboard")).url == reverse("select_role")
    selection = reverse("select_role")
    assert post(client, selection, {"role": Role.ADMIN}).status_code == 302
    admin = client.get(reverse("dashboard"))
    assert "Enabled accounts" in dict(admin.context["metrics"])
    assert b"Accounts and roles" in admin.content and b"Assigned courses" not in admin.content

    assert post(client, selection, {"role": Role.LECTURER}).status_code == 302
    lecturer = client.get(reverse("dashboard"))
    assert "Enabled accounts" not in dict(lecturer.context["metrics"])
    assert b"Assigned courses" in lecturer.content and b"Accounts and roles" not in lecturer.content
    assert client.get(reverse("accounts")).status_code == 403


def test_E_UX_03_filter_feedback_counts_only_matching_roster_rows(sample, sign):
    client = sign(sample.l1)
    path = reverse("roster", args=[sample.c1.pk])
    response = client.get(path, {"q": "S002"})
    assert response.status_code == 200
    assert b"1 record" in response.content
    assert b"Robin Example" in response.content and b"Avery Example" not in response.content
    assert b"Clear filters" in response.content
    assert b"No matching records" in client.get(path, {"q": "missing"}).content
    assert b"2 records" in client.get(path).content


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
def test_E_UX_04_keyboard_focus_and_workspace_reflow(live_server, sample):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL") or None)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(f"{live_server.url}{reverse('login')}")
        page.get_by_label("Username").fill(sample.registrar.username)
        page.get_by_label("Password").fill(sample.password)
        page.get_by_role("button", name="Sign in").click()
        expect(page.get_by_role("heading", name="Your workspace")).to_be_visible()

        destination = os.getenv("URS_WORKSPACE_EVIDENCE")
        if destination:
            target = Path(destination)
            target.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=target / "registrar-workspace-1440x900.png")

        page.keyboard.press("Tab")
        expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.get_by_role("main")).to_be_focused()

        page.set_viewport_size({"width": 390, "height": 844})
        page.get_by_role("button", name="Workspace menu").click()
        navigation = page.get_by_role("navigation", name="Workspace", exact=True)
        expect(navigation.get_by_role("link", name="Overview")).to_have_attribute("aria-current", "page")
        navigation.get_by_role("link", name="Student records").click()
        page.get_by_role("button", name="Workspace menu").click()
        expect(navigation.get_by_role("link", name="Student records")).to_have_attribute("aria-current", "page")
        page.keyboard.press("Escape")
        expect(page.get_by_role("heading", name="Student records")).to_be_visible()
        expect(page.get_by_role("searchbox", name="Search")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert page.locator(".table-wrap").evaluate("(table) => table.scrollWidth <= table.clientWidth")
        actions = page.locator(".row-actions a")
        assert actions.count() == 4
        for action in actions.all():
            bounds = action.bounding_box()
            assert bounds["width"] >= 24 and bounds["height"] >= 24

        if destination:
            page.screenshot(path=target / "registrar-records-390x844.png", full_page=True)
        browser.close()
