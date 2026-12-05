"""Run axe and keyboard checks against synthetic loopback staging."""

import argparse
import base64
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
SCREENS = {
    "student01": {"student-home": "/", "transcript": "/student/transcript/", "sessions": "/account/sessions/",
                  "account-security": "/account/security/"},
    "lecturer01": {"lecturer-home": "/", "assigned-courses": "/lecturer/courses/"},
    "registrar01": {"registrar-home": "/", "students": "/registrar/students/",
                    "create-student": "/registrar/students/new/", "enrollments": "/registrar/enrollments/",
                    "enrollment-import": "/registrar/enrollments/import/"},
    "auditor01": {"auditor-home": "/", "audit-history": "/auditor/logs/", "access-policy": "/auditor/policy/",
                  "security-activity": "/auditor/activity/"},
    "admin01": {"admin-home": "/", "accounts": "/accounts/users/", "create-account": "/accounts/users/new/"},
}
CAPTURE = {"signin", "students", "grade-error", "audit-history", "roster", "transcript", "enrollment-import",
           "security-activity", "account-security", "enrollment-preview"}


def scan(page, axe, width, label, output, *, capture=True):
    page.evaluate(axe)
    result = page.evaluate(
        """async (tags) => {
            const result = await axe.run({runOnly: {type: 'tag', values: tags}});
            const summarize = (rules) => rules.map(({id, impact, nodes}) => (
                {id, impact, targets: nodes.map(node => node.target)}));
            return {engine: result.testEngine.version, passes: result.passes.map(rule => rule.id),
                violations: summarize(result.violations), incomplete: summarize(result.incomplete)};
        }""", TAGS
    )
    result.update(screen=label, width=width, viewport_ok=page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth"))
    if capture and label in CAPTURE and width in (390, 1440):
        page.screenshot(path=output / f"{label}-{width}.png")
    return result


def keyboard(page, label):
    page.keyboard.press("Tab")
    focus = page.evaluate("""() => {
        const active = document.activeElement;
        const style = getComputedStyle(active);
        const bounds = active.getBoundingClientRect();
        return {label: active.textContent.trim(), outline: parseFloat(style.outlineWidth),
            visible: bounds.top >= 0 && bounds.left >= 0 && bounds.bottom <= innerHeight};
    }""")
    page.keyboard.press("Enter")
    return {
        "check": f"{label}-skip-link",
        "details": focus,
        "passed": (focus["label"] == "Skip to content" and focus["outline"] >= 2 and focus["visible"]
                   and page.evaluate("document.activeElement.id") == "main"),
    }


def login(page, base, username, password):
    page.goto(f"{base}/login/")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Sign in").click()
    page.get_by_role("heading", name="Your workspace").wait_for()


def grade_editor(page):
    page.get_by_role("row", name="S-001").get_by_role("link", name="Edit grade").click()


def field_error(page, name):
    field = page.get_by_label(name)
    message_ids = (field.get_attribute("aria-describedby") or "").split()
    messages = [page.locator(f'[id="{item}"]').inner_text() for item in message_ids]
    return {
        "check": "grade-error-association", "details": messages,
        "passed": field.get_attribute("aria-invalid") == "true" and any(
            "10" in message for message in messages),
    }


def reflow_check(page, label):
    return {"check": f"{label}-320px-reflow", "passed": page.evaluate(
        "document.documentElement.scrollWidth <= window.innerWidth")}


def contrast(page, label, selector):
    colors = page.locator(selector).evaluate("""element => {
        let background = element;
        while (getComputedStyle(background).backgroundColor === 'rgba(0, 0, 0, 0)') {
            background = background.parentElement;
        }
        return [getComputedStyle(element).color, getComputedStyle(background).backgroundColor];
    }""")
    def luminance(color):
        channels = [int(value) / 255 for value in color[color.index("(") + 1:color.index(")")].split(",")[:3]]
        linear = [(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
                  for value in channels]
        return sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722)))

    dark, light = sorted(map(luminance, colors))
    ratio = (light + 0.05) / (dark + 0.05)
    return {"check": label, "colors": colors, "ratio": round(ratio, 2), "passed": ratio >= 4.5}


def verify_history(browser, base, password):
    page = browser.new_page(viewport={"width": 390, "height": 844})
    login(page, base, "student01", password)
    transcript = page.goto(f"{base}/student/transcript/")
    page.get_by_role("button", name="Sign out").click()
    page.get_by_role("heading", name="Sign in").wait_for()
    page.go_back()
    logout = {"check": "logout-and-browser-back", "passed": (
        "no-store" in transcript.headers["cache-control"]
        and not page.get_by_role("heading", name="Transcript summary").is_visible()
        and page.get_by_role("heading", name="Sign in").is_visible())}
    page.close()

    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.goto(f"{base}/login/")
    page.get_by_label("Username").fill("dual01")
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Sign in").click()
    page.get_by_label("Active role").select_option("LECTURER")
    page.get_by_role("button", name="Continue").click()
    roster = page.goto(f"{base}/lecturer/courses/")
    page.goto(f"{base}/roles/select/")
    page.get_by_label("Active role").select_option("SYSTEM_ADMINISTRATOR")
    page.get_by_role("button", name="Continue").click()
    page.go_back()
    response = page.go_back()
    change = {"check": "role-switch-and-browser-back", "passed": (
        "no-store" in roster.headers["cache-control"] and response is not None and response.status == 403
        and not page.get_by_role("heading", name="Assigned courses").is_visible())}
    page.close()
    return [logout, change]


def review(browser, base, password, axe, output):
    scans, manual = [], []
    for width, height in ((1440, 900), (390, 844)):
        guest = browser.new_page(viewport={"width": width, "height": height})
        guest.goto(f"{base}/login/")
        scans.append(scan(guest, axe, width, "signin", output))
        if width == 1440:
            manual.append(contrast(guest, "sign-in-button-contrast", ".login-form .button"))
            manual.append(contrast(guest, "sign-in-intro-contrast", ".login-intro .eyebrow"))
        guest.goto(f"{base}/login/")
        manual.append(keyboard(guest, f"signin-{width}"))
        guest.get_by_label("Username").fill("invalid-synthetic")
        guest.get_by_label("Password").fill("invalid-synthetic")
        guest.get_by_role("button", name="Sign in").click()
        alert = guest.get_by_role("alert")
        manual.append({"check": f"signin-error-{width}", "passed": alert.is_visible()
                       and "Invalid username or password" in alert.inner_text()})
        scans.append(scan(guest, axe, width, "signin-error", output))
        guest.close()
        for username, screens in SCREENS.items():
            page = browser.new_page(viewport={"width": width, "height": height})
            login(page, base, username, password)
            for label, path in screens.items():
                response = page.goto(f"{base}{path}")
                if response.status != 200:
                    raise RuntimeError(f"Expected accessible screen {label}, got HTTP {response.status}")
                scans.append(scan(page, axe, width, label, output))
                if label == "registrar-home":
                    page.goto(f"{base}/")
                    manual.append(keyboard(page, f"registrar-{width}"))
            if username == "lecturer01":
                page.get_by_role("row", name="IS101").get_by_role("link", name="Open roster").click()
                scans.append(scan(page, axe, width, "roster", output))
                grade_editor(page)
                scans.append(scan(page, axe, width, "grade-edit", output))
                page.locator("main form").evaluate("form => form.noValidate = true")
                page.get_by_label("Score").fill("11")
                page.get_by_role("button", name="Save grade").click()
                manual.append(field_error(page, "Score"))
                scans.append(scan(page, axe, width, "grade-error", output))
            if username == "auditor01":
                page.goto(f"{base}/auditor/logs/")
                page.get_by_role("table").get_by_role("link").first.click()
                scans.append(scan(page, axe, width, "audit-detail", output))
            if username == "registrar01":
                page.goto(f"{base}/registrar/enrollments/import/")
                page.get_by_label("Enrollment CSV").set_input_files({
                    "name": "synthetic.csv", "mimeType": "text/csv",
                    "buffer": b"student_code,offering_code\nS-001,NW110\n",
                })
                page.get_by_role("button", name="Preview enrollments").click()
                page.get_by_role("table", name="Proposed enrollments").wait_for()
                scans.append(scan(page, axe, width, "enrollment-preview", output))
            if width == 390 and username in {"student01", "registrar01", "auditor01"}:
                page.set_viewport_size({"width": 320, "height": height})
                route = {"student01": "/student/transcript/", "registrar01": "/registrar/students/",
                         "auditor01": "/auditor/logs/"}[username]
                page.goto(f"{base}{route}")
                manual.append(reflow_check(page, username))
                if username == "auditor01":
                    page.get_by_role("table").get_by_role("link").first.click()
                    manual.append(reflow_check(page, "audit-detail"))
            page.close()
    manual.extend(verify_history(browser, base, password))
    return scans, manual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--tls-pin", required=True, help="Base64 SHA-256 of the staging certificate's SPKI.")
    parser.add_argument("--env-file", type=Path, required=True)
    parser.add_argument("--axe", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--channel", default="msedge")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535 or len(base64.b64decode(args.tls_pin, validate=True)) != 32:
        parser.error("Choose a loopback HTTPS port and its certificate pin.")
    password = next(line.split("=", 1)[1] for line in args.env_file.read_text().splitlines()
                    if line.startswith("URS_DEMO_PASSWORD="))
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            channel=args.channel, args=[f"--ignore-certificate-errors-spki-list={args.tls_pin}"],
        )
        version = browser.version
        scans, manual = review(browser, f"https://127.0.0.1:{args.port}", password,
                               args.axe.read_text(encoding="utf-8"), args.output)
        browser.close()
    report = {"browser_version": version, "tags": TAGS, "scans": scans, "manual": manual}
    (args.output / "accessibility.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    violations = [(scan["screen"], scan["width"], scan["violations"])
                  for scan in scans if scan["violations"]]
    failures = [entry for entry in manual if not entry["passed"]]
    overflow = [(scan["screen"], scan["width"]) for scan in scans if not scan["viewport_ok"]]
    print(f"{len(scans)} scanned screen/viewport pairs, {len(violations)} with axe violations, "
          f"{len(failures)} failed checks, {len(overflow)} overflowing pages")
    if violations or failures or overflow:
        print(json.dumps({"violations": violations, "failed_checks": failures, "overflow": overflow}))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
