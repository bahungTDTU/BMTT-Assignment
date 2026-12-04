"""Capture the configured local URS demo with synthetic accounts."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def sign_in(browser, account):
    context = browser.new_context(viewport={"width": 1180, "height": 800})
    page = context.new_page()
    page.goto(f"{ORIGIN}/login/")
    page.get_by_label("Username").fill(account)
    page.get_by_label("Password").fill(os.environ["URS_DEMO_PASSWORD"])
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_role("heading", name="Your workspace")).to_be_visible()
    return page


def capture():
    TARGET.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))

        admin = sign_in(browser, "admin01")
        admin.get_by_role("link", name="Accounts and roles").click()
        expect(admin.get_by_role("row", name="dual01")).to_contain_text("System Administrator")
        admin.screenshot(path=TARGET / "accounts-and-roles.png")
        assert admin.goto(f"{ORIGIN}/registrar/grades/").status == 403
        admin.screenshot(path=TARGET / "T17-administrator-denied.png")

        lecturer = sign_in(browser, "lecturer01")
        lecturer.get_by_role("link", name="Assigned courses").click()
        lecturer.get_by_role("link", name="Open roster").click()
        row = lecturer.get_by_role("row", name="S-001")

        def set_grade(value):
            row.get_by_role("link", name="Edit grade").click()
            lecturer.get_by_label("Score").fill(value)
            lecturer.get_by_role("button", name="Save grade").click()
            expect(row).to_contain_text(value)

        if "9.30" in row.inner_text():
            set_grade("8.25")
        lecturer.screenshot(path=TARGET / "T10-lecturer-grade-before.png")
        set_grade("9.30")
        lecturer.screenshot(path=TARGET / "T10-lecturer-grade-updated.png")

        auditor = sign_in(browser, "auditor01")
        auditor.get_by_role("link", name="Audit history").click()
        expect(auditor.get_by_role("cell", name="Grade updated").first).to_be_visible()
        expect(auditor.get_by_role("cell", name="Record access denied").first).to_be_visible()
        auditor.screenshot(path=TARGET / "audit-success-and-denial.png")
        browser.close()


if __name__ == "__main__":
    ORIGIN = "http://127.0.0.1:" + str(int(os.getenv("URS_EVIDENCE_PORT", "8000")))
    TARGET = Path("evidence/screenshots")
    capture()
