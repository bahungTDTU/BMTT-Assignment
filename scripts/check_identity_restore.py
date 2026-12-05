"""Verify MFA recovery from a backup of an isolated synthetic staging project."""

import argparse
import http.client
import re
import ssl
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlencode

import pyotp


ROOT = Path(__file__).resolve().parents[1]


class SyntheticBrowser:
    def __init__(self, port, certificate):
        self.port = port
        self.base = f"https://127.0.0.1:{port}"
        self.context = ssl.create_default_context(cafile=certificate)
        self.cookies = SimpleCookie()

    def send(self, method, path, data=None):
        headers = {"Cookie": "; ".join(f"{key}={value.value}" for key, value in self.cookies.items())}
        if method == "POST":
            headers.update({"Content-Type": "application/x-www-form-urlencoded", "Origin": self.base,
                            "X-CSRFToken": self.cookies["csrftoken"].value})
        connection = http.client.HTTPSConnection("127.0.0.1", self.port, context=self.context, timeout=8)
        try:
            connection.request(method, path, urlencode(data) if data is not None else None, headers)
            response = connection.getresponse()
            body = response.read().decode("utf-8")
            for key, value in response.getheaders():
                if key.lower() == "set-cookie":
                    self.cookies.load(value)
            return response.status, response.headers, body
        finally:
            connection.close()

    def password_login(self, password, *, expect_factor):
        assert self.send("GET", "/login/")[0] == 200
        status, headers, _ = self.send("POST", "/login/", {"username": "student01", "password": password})
        assert status == 302
        assert headers["Location"] == ("/login/verify/" if expect_factor else "/")

    def complete_login(self, code):
        status, headers, _ = self.send("POST", "/login/verify/", {"code": code})
        assert status == 302 and headers["Location"] == "/"
        status, _, profile = self.send("GET", "/student/profile/")
        assert status == 200 and "S-001" in profile and "S-002" not in profile
        assert self.send("GET", "/auditor/logs/")[0] == 403


def run(*command, capture=False):
    return subprocess.run(command, cwd=ROOT, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "target"):
        parser.add_argument(f"--{name}-project", required=True)
        parser.add_argument(f"--{name}-env", type=Path, required=True)
        parser.add_argument(f"--{name}-cert", type=Path, required=True)
        parser.add_argument(f"--{name}-port", type=int, required=True)
    parser.add_argument("archive", type=Path)
    options = parser.parse_args()
    projects = [options.source_project, options.target_project]
    if (len(set(projects)) != 2 or not all(re.fullmatch(r"urs-stage-[a-z0-9-]+", p) for p in projects)
            or not options.archive.resolve().is_relative_to(ROOT / ".local")
            or options.source_port == options.target_port):
        parser.error("Use distinct isolated staging projects and ports, with the archive inside .local.")

    password = next(line.partition("=")[2] for line in options.source_env.read_text().splitlines()
                    if line.startswith("URS_DEMO_PASSWORD="))
    source = SyntheticBrowser(options.source_port, options.source_cert)
    source.password_login(password, expect_factor=False)
    status, headers, _ = source.send("POST", "/account/security/enroll/start/")
    assert status == 302 and headers["Location"] == "/account/security/enroll/"
    status, headers, form = source.send("GET", "/account/security/enroll/")
    assert status == 200 and "no-store" in headers["Cache-Control"]
    match = re.search(r'data-testid="setup-key">([A-Z2-7]{32})<', form)
    assert match is not None
    totp = pyotp.TOTP(match.group(1))
    status, headers, body = source.send("POST", "/account/security/enroll/", {"code": totp.now()})
    assert status == 200 and "no-store" in headers["Cache-Control"]
    codes = re.findall(r'<code class="identity-code">([0-9a-f]{12}\.[A-Za-z0-9_-]{24})</code>', body)
    assert len(codes) == 8
    original = SyntheticBrowser(options.source_port, options.source_cert)
    original.password_login(password, expect_factor=True)
    original.complete_login(codes[0])

    recovery = [sys.executable, "scripts/local_recovery.py"]
    source_args = ["--project", options.source_project, "--env-file", str(options.source_env)]
    target_args = ["--project", options.target_project, "--env-file", str(options.target_env)]
    compose = ["docker", "compose", "-f", "compose.staging.yaml"]
    source_compose = [*compose, "-p", options.source_project, "--env-file", str(options.source_env)]
    target_compose = [*compose, "-p", options.target_project, "--env-file", str(options.target_env)]
    run(*source_compose, "stop", "proxy", "web")
    before = run(*recovery, *source_args, "snapshot", capture=True)
    run(*recovery, *source_args, "backup", str(options.archive))
    run(*recovery, *target_args, "restore", str(options.archive))
    after = run(*recovery, *target_args, "snapshot", capture=True)
    assert before == after and len(after.splitlines()) == 15
    print("All 15 persistent table fingerprints matched, including the encrypted factor and recovery verifiers.")
    run(*target_compose, "up", "-d", "--build", "--wait", "proxy")

    restored = SyntheticBrowser(options.target_port, options.target_cert)
    restored.password_login(password, expect_factor=True)
    next_step = datetime.now(UTC) + timedelta(seconds=30)
    restored.complete_login(totp.at(next_step))
    recovery_browser = SyntheticBrowser(options.target_port, options.target_cert)
    recovery_browser.password_login(password, expect_factor=True)
    status, _, _ = recovery_browser.send("POST", "/login/verify/", {"code": codes[0]})
    assert status == 400
    recovery_browser.complete_login(codes[1])
    print("Restored HTTPS accepted the enrolled authenticator and an unused recovery code. The spent code stayed invalid.")


if __name__ == "__main__":
    main()
