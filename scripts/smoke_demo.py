"""Run a repeatable browser acceptance flow on an isolated synthetic URS demo."""
import os
from pathlib import Path
import secrets
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def button(page, name):
    page.get_by_role("button", name=name, exact=True).click()


def link(page, name):
    workspace = page.get_by_role("navigation", name="Workspace", exact=True)
    navigation_link = workspace.get_by_role("link", name=name, exact=True)
    if navigation_link.count():
        navigation_link.click()
    else:
        page.get_by_role("link", name=name, exact=True).click()


def open_workspace(page, title):
    link(page, "University Records")
    link(page, title)


def search(page, value):
    page.get_by_label("Search").fill(value)
    button(page, "Apply filters")


def record_id(row, action):
    href = row.get_by_role("link", name=action, exact=True).get_attribute("href")
    return int(urlsplit(href).path.rstrip("/").split("/")[-2])


def sign_in(browser, base_url, username, password, *, heading="Your workspace"):
    page = browser.new_page(viewport={"width": 1200, "height": 820})
    page.goto(f"{base_url}/login/")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    button(page, "Sign in")
    expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible()
    return page


def stage_account(admin, username, password):
    open_workspace(admin, "Accounts and roles")
    link(admin, "Create account")
    admin.get_by_label("Username").fill(username)
    admin.get_by_label("Password").fill(password)
    button(admin, "Create account")
    search(admin, username)
    admin.get_by_role("row", name=username).get_by_role("link", name="Manage roles").click()
    admin.get_by_label("Role").select_option("STUDENT")
    admin.get_by_label("Operation").select_option("add")
    button(admin, "Save role change")
    search(admin, username)
    row = admin.get_by_role("row", name=username)
    expect(row).to_contain_text("Student")
    return record_id(row, "Manage roles")


def register_student(registrar, username, code, course_code, course_title):
    open_workspace(registrar, "Student records")
    link(registrar, "Create student record")
    registrar.get_by_label("Student account").select_option(label=username)
    registrar.get_by_label("Code").fill(code)
    registrar.get_by_label("Full name").fill("Release Example")
    registrar.get_by_label("Program").fill("Computing")
    button(registrar, "Create record")
    search(registrar, code)
    expect(registrar.get_by_role("row", name=code)).to_contain_text("Release Example")
    open_workspace(registrar, "Enrollments")
    link(registrar, "Create enrollment")
    registrar.get_by_label("Student").select_option(label=f"{code} · Release Example")
    registrar.get_by_label("Course").select_option(label=f"{course_code} · {course_title}")
    button(registrar, "Create enrollment")
    search(registrar, code)
    row = registrar.get_by_role("row", name=code)
    expect(row).to_contain_text("Active")
    return record_id(row, "Change status")


def grade_student(lecturer, code, course_code):
    open_workspace(lecturer, "Assigned courses")
    lecturer.get_by_role("row", name=course_code).get_by_role("link", name="Open roster").click()
    search(lecturer, code)
    lecturer.get_by_role("row", name=code).get_by_role("link", name="Record grade").click()
    lecturer.get_by_label("Score").fill("8.60")
    button(lecturer, "Save grade")
    search(lecturer, code)
    row = lecturer.get_by_role("row", name=code)
    expect(row).to_contain_text("8.60")
    grade_id = record_id(row, "Edit grade")
    row.get_by_role("link", name="Grade history").click()
    expect(lecturer.get_by_role("cell", name="8.60")).to_be_visible()
    return grade_id


def review_audit(auditor, events):
    open_workspace(auditor, "Audit history")
    for label, target in events.items():
        auditor.get_by_label("Event").select_option(label=label)
        button(auditor, "Apply filters")
        rows = auditor.get_by_role("row").filter(has=auditor.get_by_role("cell", name=target, exact=True))
        expect(rows.get_by_role("cell", name=label, exact=True).first).to_be_visible()
    expect(auditor.get_by_role("columnheader", name="Actions")).to_have_count(0)


def run(browser, base_url, demo_password, course_code, course_title):
    suffix = secrets.token_hex(4)
    username = f"release_{suffix}"
    code = f"Q-{suffix.upper()}"
    rotated_password = secrets.token_urlsafe(32)

    admin = sign_in(browser, base_url, "admin01", demo_password)
    user_id = stage_account(admin, username, demo_password)
    assert admin.goto(f"{base_url}/registrar/grades/").status == 403
    print("Administrator provisions a Student account and receives HTTP 403 on the grade register.")

    registrar = sign_in(browser, base_url, "registrar01", demo_password)
    enrollment_id = register_student(registrar, username, code, course_code, course_title)
    lecturer = sign_in(browser, base_url, "lecturer01", demo_password)
    grade_id = grade_student(lecturer, code, course_code)
    open_workspace(registrar, "Grade register")
    search(registrar, code)
    expect(registrar.get_by_role("row", name=code)).to_contain_text("8.60")
    expect(registrar.get_by_role("columnheader", name="Actions")).to_have_count(0)
    print("Registrar provisions a profile and enrollment, Lecturer grades it, Registrar reads the grade.")

    student = sign_in(browser, base_url, username, demo_password)
    open_workspace(student, "My profile")
    link(student, "Update contact information")
    student.get_by_label("Address").fill("Synthetic release campus")
    button(student, "Save contact information")
    expect(student.locator('[data-field="address"]')).to_have_text("Synthetic release campus")
    open_workspace(student, "My enrollments and grades")
    expect(student.get_by_role("cell", name="8.60")).to_be_visible()
    link(student, "Change password")
    student.locator('[name="old_password"]').fill(demo_password)
    student.locator('[name="new_password1"]').fill(rotated_password)
    student.locator('[name="new_password2"]').fill(rotated_password)
    button(student, "Save password")
    expect(student.get_by_role("heading", name="Your workspace")).to_be_visible()
    print("Student reads their grade, updates contact details and changes their password.")

    other_session = sign_in(browser, base_url, username, rotated_password)
    link(student, "Sessions")
    expect(student.get_by_role("heading", name="Current session")).to_be_visible()
    student.get_by_text("Review revoking other sessions", exact=True).click()
    button(student, "Revoke other sessions")
    expect(student.get_by_role("heading", name="Sessions", exact=True)).to_be_visible()
    other_session.goto(f"{base_url}/student/profile/")
    expect(other_session.get_by_role("heading", name="Sign in")).to_be_visible()
    other_session.close()
    print("A Student revokes a second browser session and continues in the current browser.")

    open_workspace(registrar, "Enrollments")
    search(registrar, code)
    registrar.get_by_role("row", name=code).get_by_role("link", name="Change status").click()
    registrar.get_by_label("Status").select_option("WITHDRAWN")
    button(registrar, "Save status")
    open_workspace(student, "My transcript")
    expect(student.get_by_role("row", name=course_code)).to_contain_text("Withdrawn")
    expect(student.get_by_role("cell", name="8.60")).to_be_visible()
    print("Withdrawal retains the grade and displays the updated status on the private transcript.")

    open_workspace(admin, "Accounts and roles")
    search(admin, username)
    admin.get_by_role("row", name=username).get_by_role("link", name="Disable", exact=True).click()
    button(admin, "Disable account")
    search(admin, username)
    expect(admin.get_by_role("row", name=username)).to_contain_text("Disabled")
    admin.get_by_role("row", name=username).get_by_role("link", name="Re-enable").click()
    button(admin, "Re-enable account")
    student.goto(f"{base_url}/student/profile/")
    expect(student.get_by_role("heading", name="Sign in")).to_be_visible()
    sign_in(browser, base_url, username, rotated_password).close()
    print("Disabling and re-enabling an account invalidates the old session and allows a fresh sign-in.")

    dual = sign_in(browser, base_url, "dual01", demo_password, heading="Choose an active role")
    dual.get_by_label("Active role").select_option("LECTURER")
    button(dual, "Continue")
    navigation = dual.get_by_role("navigation", name="Workspace", exact=True)
    expect(navigation.get_by_role("link", name="Assigned courses", exact=True)).to_be_visible()
    expect(dual.get_by_role("link", name="Accounts and roles")).to_have_count(0)
    link(dual, "Change role")
    dual.get_by_label("Active role").select_option("SYSTEM_ADMINISTRATOR")
    button(dual, "Continue")
    expect(navigation.get_by_role("link", name="Accounts and roles", exact=True)).to_be_visible()
    expect(dual.get_by_role("link", name="Assigned courses")).to_have_count(0)
    print("Dual-role account switches between separate Lecturer and Administrator workspaces.")

    auditor = sign_in(browser, base_url, "auditor01", demo_password)
    review_audit(auditor, {
        "User created": f"user #{user_id}",
        "Role assigned": f"user #{user_id}",
        "Enrollment changed": f"enrollment #{enrollment_id}",
        "Grade created": f"grade #{grade_id}",
        "Password changed": f"user #{user_id}",
        "Other sessions revoked": f"user #{user_id}",
        "User disabled": f"user #{user_id}",
        "User enabled": f"user #{user_id}",
    })
    auditor.get_by_label("Event").select_option(label="Other sessions revoked")
    auditor.get_by_text("More audit filters", exact=True).click()
    auditor.get_by_label("Actor ID").fill(str(user_id))
    button(auditor, "Apply filters")
    link(auditor, "Other sessions revoked")
    expect(auditor.get_by_role("heading", name="Other sessions revoked")).to_be_visible()
    expect(auditor.get_by_text("Authentication and sessions")).to_be_visible()
    expect(auditor.get_by_text("Request ID", exact=True)).to_be_visible()
    open_workspace(auditor, "Access-control configuration")
    expect(auditor.get_by_role("heading", name="Role memberships")).to_be_visible()
    print("Auditor filters by actor, reads correlated event detail and reviews the read-only policy.")
    evidence = os.getenv("URS_SMOKE_EVIDENCE_DIR")
    if evidence:
        destination = Path(evidence)
        destination.mkdir(parents=True, exist_ok=True)
        auditor.screenshot(path=destination / "release-auditor-account-status.png")

    mobile = browser.new_page(viewport={"width": 375, "height": 812})
    mobile.goto(f"{base_url}/login/")
    expect(mobile.get_by_role("button", name="Sign in")).to_be_visible()
    assert mobile.locator("body").evaluate("(body) => body.scrollWidth <= window.innerWidth")
    print("Mobile sign-in is visible at 375 px without horizontal overflow.")


def main():
    url = urlsplit(os.getenv("URS_SMOKE_URL", "http://127.0.0.1:8000"))
    pin = os.getenv("URS_SMOKE_TLS_SPKI_SHA256")
    valid_demo = url.scheme == "http" and url.hostname in {"127.0.0.1", "localhost", "web"}
    valid_staging = url.scheme == "https" and url.hostname in {"127.0.0.1", "localhost"} and pin
    if not (valid_demo or valid_staging):
        raise SystemExit("Run this acceptance flow only against an isolated local demo.")
    with sync_playwright() as playwright:
        options = {"args": [f"--ignore-certificate-errors-spki-list={pin}"]} if valid_staging else {}
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"), **options)
        run(browser, url.geturl().rstrip("/"), os.environ["URS_DEMO_PASSWORD"],
            os.getenv("URS_SMOKE_COURSE_CODE", "IS101"),
            os.getenv("URS_SMOKE_COURSE_TITLE", "Information Security"))
        browser.close()


if __name__ == "__main__":
    main()
