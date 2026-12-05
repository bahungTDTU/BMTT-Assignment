"""Capture live URS screens against a disposable synthetic loopback demo."""

import argparse
import base64
import json
from pathlib import Path
from urllib.parse import urlsplit

import pyotp
from playwright.sync_api import sync_playwright

from audit_staging_accessibility import login, scan

VIEWPORTS = {320: 820, 390: 844, 768: 1024, 1024: 768, 1440: 900}
PAGES = {
    "student01": {
        "student-overview": "/", "student-profile": "/student/profile/",
        "student-enrollments": "/student/enrollments/", "transcript": "/student/transcript/",
        "password": "/account/password/", "sessions": "/account/sessions/",
        "security": "/account/security/", "step-up": "/account/security/verify/",
    },
    "lecturer01": {"lecturer-overview": "/", "assigned-courses": "/lecturer/courses/"},
    "registrar01": {
        "registrar-overview": "/", "student-records": "/registrar/students/",
        "student-create": "/registrar/students/new/", "registrar-enrollments": "/registrar/enrollments/",
        "enrollment-create": "/registrar/enrollments/new/", "grade-register": "/registrar/grades/",
        "import-upload": "/registrar/enrollments/import/",
    },
    "auditor01": {
        "auditor-overview": "/", "audit-history": "/auditor/logs/", "audit-policy": "/auditor/policy/",
        "security-activity": "/auditor/activity/",
    },
    "admin01": {
        "admin-overview": "/", "accounts": "/accounts/users/", "account-create": "/accounts/users/new/",
        "select-role": "/roles/select/",
    },
}


def open_page(page, base, route, status=200):
    response = page.goto(base + route)
    if response.status != status:
        raise RuntimeError(f"Expected HTTP {status} for {route}, received {response.status}")


def follow(page, base, root, links, record, label):
    open_page(page, base, root)
    row = page.get_by_role("row", name=record)
    for control, screen in links.items():
        link = row.get_by_role("link", name=control, exact=True)
        path = urlsplit(link.get_attribute("href")).path
        open_page(page, base, path)
        label(screen)
        open_page(page, base, root)


def review(browser, base, password, output, widths, captures, grade_flow=False, import_flow=False, factor_flow=False,
           axe=None):
    results = []
    for width in widths:
        error_count = []
        external = set()
        asset_failures = set()

        def session():
            page = browser.new_page(viewport={"width": width, "height": VIEWPORTS[width]},
                                    timezone_id="UTC", reduced_motion="reduce", device_scale_factor=1)
            page.set_default_timeout(7000)
            page.on("pageerror", lambda error: error_count.append(type(error).__name__))
            page.on("request", lambda request: external.add(urlsplit(request.url).netloc)
                    if urlsplit(request.url).scheme in {"http", "https"} and not request.url.startswith(base + "/")
                    else None)
            page.on("response", lambda response: asset_failures.add(urlsplit(response.url).path)
                    if response.status >= 400 and urlsplit(response.url).path.startswith("/static/") else None)
            return page

        def record(page, name):
            path = urlsplit(page.url).path
            page.locator("main h1").wait_for()
            page.evaluate("document.fonts.ready")
            if name in captures:
                page.screenshot(path=output / f"{name}-{width}.png", animations="disabled")
            details = {
                "screen": name, "width": width, "height": VIEWPORTS[width], "path": path,
                "heading": page.locator("main h1").first.inner_text(),
                "overflow": page.evaluate("document.documentElement.scrollWidth > innerWidth"),
            }
            if axe:
                result = scan(page, axe, width, name, output, capture=False)
                details.update({key: result[key] for key in ("engine", "violations", "incomplete")})
            results.append(details)

        guest = session()
        open_page(guest, base, "/login/")
        record(guest, "signin")
        guest.keyboard.press("Tab")
        assert guest.evaluate("document.activeElement.getAttribute('href')") == "#main"
        guest.get_by_label("Username").fill("invalid-synthetic")
        guest.get_by_label("Password").fill("invalid-synthetic")
        guest.get_by_role("button", name="Sign in").click()
        guest.get_by_role("alert").first.wait_for()
        record(guest, "signin-error")
        open_page(guest, base, "/missing-synthetic-route/", 404)
        record(guest, "not-found")
        guest.close()

        for username, routes in PAGES.items():
            page = session()
            login(page, base, username, password)
            for name, path in routes.items():
                open_page(page, base, path)
                record(page, name)
                if name == "student-overview":
                    toggle = page.get_by_role("button", name="Workspace menu")
                    if toggle.is_visible():
                        toggle.press("Enter")
                        drawer = page.get_by_role("dialog", name="Workspace menu")
                        drawer.wait_for()
                        record(page, "workspace-drawer")
                        page.keyboard.press("Escape")
                        drawer.wait_for(state="hidden")
            if username == "student01":
                open_page(page, base, "/student/profile/")
                page.get_by_role("link", name="Update contact information").click()
                record(page, "student-contact")
                profile_id = urlsplit(page.url).path.split("/")[-3]
                open_page(page, base, f"/students/{profile_id}/grades/")
                record(page, "student-enrollment-alias")
                open_page(page, base, "/auditor/logs/", 403)
                record(page, "forbidden")
            elif username == "lecturer01":
                open_page(page, base, "/lecturer/courses/")
                page.get_by_role("row", name="IS101").get_by_role("link", name="Open roster").click()
                record(page, "roster")
                roster = urlsplit(page.url).path
                follow(page, base, roster, {"Edit grade": "grade-edit", "Grade history": "grade-history"},
                       "S-001", lambda name: record(page, name))
                page.get_by_role("row", name="S-002").get_by_role("link", name="Record grade").click()
                record(page, "grade-create")
                open_page(page, base, roster)
                page.get_by_role("row", name="S-001").get_by_role("link", name="Edit grade").click()
                grade_route = urlsplit(page.url).path
                page.locator("main form").evaluate("form => form.noValidate = true")
                page.get_by_label("Score").fill("11")
                page.get_by_role("button", name="Save grade").click()
                assert page.get_by_label("Score").get_attribute("aria-invalid") == "true"
                record(page, "grade-error")
                if grade_flow:
                    other = session()
                    login(other, base, username, password)
                    open_page(other, base, grade_route)
                    open_page(page, base, grade_route)
                    page.get_by_label("Score").fill("8.50")
                    page.get_by_role("button", name="Save grade").click()
                    page.get_by_role("status").filter(has_text="Grade saved.").wait_for()
                    other.get_by_label("Score").fill("9.00")
                    with other.expect_response(
                        lambda response: response.request.method == "POST" and response.url == base + grade_route,
                    ) as rejected:
                        other.get_by_role("button", name="Save grade").click()
                    assert rejected.value.status == 409
                    record(other, "grade-conflict")
                    other.get_by_role("link", name="Open current grade").click()
                    assert other.get_by_label("Score").input_value() == "8.50"
                    other.close()
                open_page(page, base, "/lecturer/courses/?q=unmatched-synthetic")
                record(page, "no-matching-courses")
            elif username == "registrar01":
                follow(page, base, "/registrar/students/",
                       {"Edit record": "student-record-edit", "Transcript": "registrar-transcript"},
                       "S-001", lambda name: record(page, name))
                details = page.get_by_role("row", name="S-001").get_by_role("link", name="S-001", exact=True)
                if details.count():
                    details.click()
                    record(page, "registrar-student-detail")
                    page.get_by_role("link", name="Change status").first.click()
                    record(page, "enrollment-status")
                open_page(page, base, "/registrar/enrollments/import/")
                csv = {
                    "name": "synthetic.csv", "mimeType": "text/csv",
                    "buffer": b"student_code,offering_code\nS-001,NW110\n",
                }
                if import_flow:
                    page.get_by_label("Enrollment CSV").set_input_files({**csv, "buffer": b"invalid,header\n"})
                    page.get_by_role("button", name="Preview enrollments").click()
                    page.get_by_role("alert").first.wait_for()
                    record(page, "import-error")
                page.get_by_label("Enrollment CSV").set_input_files(csv)
                page.get_by_role("button", name="Preview enrollments").click()
                page.get_by_role("table", name="Proposed enrollments").wait_for()
                record(page, "import-preview")
                if import_flow:
                    discarded = urlsplit(page.url).path
                    page.get_by_role("button", name="Discard preview").click()
                    page.get_by_role("status").filter(has_text="Enrollment preview discarded.").wait_for()
                    open_page(page, base, discarded, 404)
                    open_page(page, base, "/registrar/enrollments/import/")
                    page.get_by_label("Enrollment CSV").set_input_files(csv)
                    page.get_by_role("button", name="Preview enrollments").click()
                    page.get_by_role("button", name="Confirm enrollment import").click()
                    page.get_by_role("status").filter(has_text="Created 1 new enrollment.").wait_for()
                    record(page, "import-result")
                    page.get_by_role("link", name="Open enrollments").click()
                    assert page.get_by_role("row", name="S-001").filter(has_text="NW110").count() == 1
            elif username == "auditor01":
                open_page(page, base, "/auditor/logs/")
                page.get_by_role("table").get_by_role("link").first.click()
                record(page, "audit-detail")
            else:
                follow(page, base, "/accounts/users/",
                       {"Manage roles": "manage-roles", "Disable": "disable-account"},
                       "student01", lambda name: record(page, name))
                account = page.get_by_role("row", name="student01").get_by_role("link", name="student01", exact=True)
                if account.count():
                    account.click()
                    record(page, "admin-account-detail")
                open_page(page, base, "/accounts/users/")
                page.get_by_role("row", name="disabled01").get_by_role("link", name="Re-enable", exact=True).click()
                record(page, "enable-account")
            page.close()

        if factor_flow:
            enrolled = session()
            login(enrolled, base, "student01", password)
            open_page(enrolled, base, "/account/security/")
            enrolled.get_by_role("button", name="Set up authenticator").click()
            secret = enrolled.get_by_test_id("setup-key").inner_text()
            enrolled.get_by_label("Authenticator code").fill(pyotp.TOTP(secret).now())
            enrolled.get_by_role("button", name="Enable authenticator").click()
            enrolled.get_by_role("heading", name="Save your recovery codes").wait_for()
            code = enrolled.locator(".identity-code").first.inner_text()
            enrolled.close()

            challenge = session()
            open_page(challenge, base, "/login/")
            challenge.get_by_label("Username").fill("student01")
            challenge.get_by_label("Password").fill(password)
            challenge.get_by_role("button", name="Sign in").click()
            challenge.get_by_role("heading", name="Verify sign-in").wait_for()
            record(challenge, "factor-challenge")
            challenge.get_by_label("Authenticator or recovery code").fill("unrecognized-code")
            challenge.get_by_role("button", name="Verify sign-in").click()
            challenge.get_by_role("alert").wait_for()
            record(challenge, "factor-error")
            challenge.get_by_label("Authenticator or recovery code").fill(code)
            challenge.get_by_role("button", name="Verify sign-in").click()
            challenge.get_by_role("heading", name="Your workspace").wait_for()
            challenge.close()

        assert not error_count, error_count
        assert not external, sorted(external)
        assert not asset_failures, sorted(asset_failures)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--env-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--widths", nargs="+", type=int, choices=VIEWPORTS, default=[1440, 768, 390])
    parser.add_argument("--grade-flow", action="store_true", help="Exercise two grade edits on the synthetic fixture.")
    parser.add_argument("--import-flow", action="store_true", help="Commit one enrollment in a fresh synthetic demo.")
    parser.add_argument("--factor-flow", action="store_true", help="Enroll a test factor in a fresh synthetic demo.")
    parser.add_argument("--axe", type=Path, help="Run the existing axe rules from a local script file.")
    parser.add_argument("--tls-pin", help="Enable HTTPS with the loopback certificate's base64 SHA-256 SPKI.")
    parser.add_argument("--capture", nargs="*", default=list(PAGES["student01"]) + [
        "signin", "lecturer-overview", "roster", "grade-edit", "registrar-overview", "student-records",
        "import-preview", "auditor-overview", "audit-history", "admin-overview", "accounts", "forbidden",
    ])
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Choose a valid loopback port.")
    if (args.import_flow or args.factor_flow) and len(args.widths) != 1:
        parser.error("Use a fresh demo and one width for the write workflow.")
    if args.tls_pin and len(base64.b64decode(args.tls_pin, validate=True)) != 32:
        parser.error("Supply a valid staging certificate pin.")
    password = next(line.partition("=")[2] for line in args.env_file.read_text().splitlines()
                    if line.startswith("URS_DEMO_PASSWORD="))
    args.output.mkdir(parents=True, exist_ok=True)
    axe = args.axe.read_text(encoding="utf-8") if args.axe else None
    scheme = "https" if args.tls_pin else "http"
    browser_args = [f"--ignore-certificate-errors-spki-list={args.tls_pin}"] if args.tls_pin else []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", args=browser_args)
        results = review(browser, f"{scheme}://127.0.0.1:{args.port}", password, args.output,
                         args.widths, set(args.capture), args.grade_flow, args.import_flow, args.factor_flow, axe)
        report = {"browser": browser.version, "scans": results,
                  "page_errors": 0, "external_origins": 0, "static_response_errors": 0}
        browser.close()
    (args.output / "screens.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{len(results)} real browser screen checks, {sum(row['overflow'] for row in results)} with page overflow.")
    if axe:
        violations = sum(len(row["violations"]) for row in results)
        incomplete = sum(len(row["incomplete"]) for row in results)
        print(f"axe {results[0]['engine']}: {violations} violations and {incomplete} incomplete findings.")
        if violations or any(row["overflow"] for row in results):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
