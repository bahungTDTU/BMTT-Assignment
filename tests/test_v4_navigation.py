import os

import pytest
from playwright.sync_api import expect, sync_playwright


def sign_in(page, base, actor, password):
    page.goto(f"{base}/login/")
    page.get_by_label("Username").fill(actor.username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Sign in").click()
    expect(page.get_by_role("heading", name="Your workspace")).to_be_visible()


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("width", [320, 375, 390, 768])
def test_V4_UX_06_drawer_keyboard_focus_and_scope(live_server, sample, width):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        page = browser.new_page(viewport={"width": width, "height": 844})
        page.set_default_timeout(7000)
        sign_in(page, live_server.url, sample.s1, sample.password)
        toggle = page.get_by_role("button", name="Workspace menu")
        page.keyboard.press("Tab")
        expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
        page.keyboard.press("Tab")
        expect(toggle).to_be_focused()
        page.keyboard.press("Enter")
        drawer = page.get_by_role("dialog", name="Workspace menu")
        expect(drawer.get_by_role("button", name="Close menu")).to_be_focused()
        expect(drawer.get_by_role("link", name="Overview")).to_have_attribute("aria-current", "page")
        expect(drawer.get_by_role("link", name="Audit history")).to_have_count(0)
        page.keyboard.press("Escape")
        expect(drawer).to_be_hidden()
        expect(toggle).to_be_focused()
        expect(toggle).to_have_attribute("aria-expanded", "false")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()


@pytest.mark.browser
@pytest.mark.django_db(transaction=True)
def test_V4_UX_01_login_controls_and_no_script_fallback(live_server, sample):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{live_server.url}/login/")
        password = page.get_by_label("Password")
        expect(password).to_have_attribute("autocomplete", "current-password")
        toggle = page.get_by_role("button", name="Show password")
        toggle.click()
        expect(password).to_have_attribute("type", "text")
        page.get_by_role("button", name="Hide password").press("Space")
        expect(password).to_have_attribute("type", "password")

        fallback = browser.new_page(java_script_enabled=False, viewport={"width": 390, "height": 844})
        sign_in(fallback, live_server.url, sample.s1, sample.password)
        fallback.get_by_role("link", name="My transcript").click()
        expect(fallback.get_by_role("heading", name="Transcript summary")).to_be_visible()
        browser.close()
