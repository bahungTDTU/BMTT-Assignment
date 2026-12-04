import os
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

from urs.models import Student


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
def test_T19_stored_markup_displays_as_literal_text(live_server, sample):
    sentinel = "<strong>North & South</strong>"
    with sync_playwright() as playwright:
        channel = os.getenv("URS_BROWSER_CHANNEL")
        browser = playwright.chromium.launch(channel=channel)
        page = browser.new_page(viewport={"width": 1160, "height": 750})
        page.goto(f"{live_server.url}/login/")
        page.get_by_label("Username").fill(sample.s1.username)
        page.get_by_label("Password").fill(sample.password)
        page.get_by_role("button", name="Sign in").click()
        page.get_by_role("link", name="My profile").click()
        page.get_by_role("link", name="Update contact information").click()
        page.get_by_label("Address").fill(sentinel)
        page.get_by_role("button", name="Save contact information").click()
        address = page.locator('[data-field="address"]')
        expect(address).to_have_text(sentinel)
        expect(address.locator("strong")).to_have_count(0)
        response = page.reload()
        assert "default-src 'none'" in response.headers["content-security-policy"]
        destination = os.getenv("URS_BROWSER_EVIDENCE_DIR")
        if destination:
            destination = Path(destination)
            destination.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=destination / "T19-literal-markup.png")
        browser.close()
    assert Student.objects.get(pk=sample.p1.pk).address == sentinel
