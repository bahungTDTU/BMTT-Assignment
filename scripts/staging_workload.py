"""Exercise a fixed ten-user workload on the isolated URS HTTPS staging fixture."""

import argparse
import http.client
import json
import math
import ssl
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from http.cookies import SimpleCookie
from pathlib import Path
from time import perf_counter
from urllib.parse import urlencode


class RevisionField(HTMLParser):
    value = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "input" and attributes.get("name") == "revision":
            self.value = int(attributes["value"])


class Session:
    def __init__(self, port, tls, username, routes, grade=None, score_prefix=None):
        self.connection = http.client.HTTPSConnection("127.0.0.1", port, context=tls, timeout=8)
        self.origin = f"https://127.0.0.1:{port}"
        self.cookies = SimpleCookie()
        self.username = username
        self.routes = routes
        self.grade = grade
        self.score_prefix = score_prefix
        self.measurements = []

    def request(self, phase, label, path, *, form=None, expected=200):
        method = "GET" if form is None else "POST"
        headers = {"Cookie": "; ".join(f"{name}={cookie.value}" for name, cookie in self.cookies.items())}
        if form is not None:
            headers.update({"Content-Type": "application/x-www-form-urlencoded", "Origin": self.origin,
                            "X-CSRFToken": self.cookies["csrftoken"].value})
        started = perf_counter()
        status, request_id, problem = 0, None, None
        try:
            self.connection.request(method, path, urlencode(form) if form is not None else None, headers)
            response = self.connection.getresponse()
            status = response.status
            request_id = response.getheader("X-Request-ID")
            body = response.read()
            for name, value in response.getheaders():
                if name.lower() == "set-cookie":
                    self.cookies.load(value)
        except (OSError, http.client.HTTPException) as exc:
            problem = type(exc).__name__
            raise RuntimeError(f"{label} transport error ({problem})") from exc
        finally:
            self.measurements.append({
                "phase": phase, "label": label, "method": method, "status": status,
                "expected_status": expected, "error": problem, "request_id": request_id,
                "client_ms": round((perf_counter() - started) * 1000, 2),
            })
        if status != expected or not request_id:
            raise RuntimeError(f"{label} returned HTTP {status}, expected {expected}, or omitted its request ID")
        return response, body

    def login(self, password):
        response, _ = self.request("login", "login-post", "/login/", expected=302,
                                   form={"username": self.username, "password": password})
        if response.getheader("Location") != "/" or "sessionid" not in self.cookies:
            raise RuntimeError("Synthetic sign-in did not produce a workspace session")

    def reads(self, name, count):
        for index in range(count):
            label, path = self.routes[index % len(self.routes)]
            self.request(name, label, path)

    def mixed(self):
        if self.grade is None:
            self.reads("mixed", 9)
            return
        path = f"/grades/{self.grade}/edit/"
        previous = None
        for index in range(1, 5):
            _, body = self.request("mixed", "grade-edit", path)
            field = RevisionField()
            field.feed(body.decode())
            if field.value is None or (previous is not None and field.value != previous + 1):
                raise RuntimeError("Grade form did not expose the expected revision")
            previous = field.value
            self.request("mixed", "grade-save", path, expected=302,
                         form={"score": f"{self.score_prefix}.{index}5", "revision": field.value})

    def verify(self):
        if self.username == "u6-student-001":
            _, body = self.request("verification", "student-transcript", "/student/transcript/")
            if b"LOAD-0001" not in body or b"LOAD-0002" in body:
                raise RuntimeError("Student transcript scope changed")
            self.request("verification", "student-audit-denial", "/auditor/logs/", expected=403)
        if self.grade is not None:
            _, body = self.request("verification", "grade-history", f"/grades/{self.grade}/history/")
            if f"{self.score_prefix}.45".encode() not in body:
                raise RuntimeError("Grade history did not contain the last submitted result")


def population(port, tls, manifest):
    for index in range(1, 5):
        yield Session(port, tls, f"u6-student-{index:03d}", [
            ("student-transcript", "/student/transcript/"), ("student-home", "/"),
            ("student-enrollments", "/student/enrollments/"),
        ])
    for index, (course, grade) in enumerate(zip(manifest["course_ids"], manifest["grade_ids"], strict=True), start=1):
        yield Session(port, tls, f"u6-lecturer-{index:03d}", [
            ("roster", f"/lecturer/courses/{course}/roster/"), ("assigned", "/lecturer/courses/"),
            ("grade-history", f"/grades/{grade}/history/"),
        ], grade=grade, score_prefix=6 + index)
    for index in range(1, 3):
        yield Session(port, tls, f"u6-registrar-{index:03d}", [
            ("student-records", "/registrar/students/"), ("enrollments", "/registrar/enrollments/"),
            ("grade-register", "/registrar/grades/"),
        ])
    for index in range(1, 3):
        yield Session(port, tls, f"u6-auditor-{index:03d}", [
            ("audit-history", "/auditor/logs/"), ("audit-filter", "/auditor/logs/?event=GRADE_UPDATED"),
            ("policy", "/auditor/policy/"),
        ])


def save_json(path, document):
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def run(args):
    manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    for prompt in ("course_ids", "grade_ids"):
        if len(manifest[prompt]) != 2 or not all(type(value) is int and value > 0 for value in manifest[prompt]):
            raise SystemExit("Use the workload fixture manifest from the isolated staging setup.")
    if not 1 <= args.port <= 65535:
        raise SystemExit("Choose a loopback HTTPS port.")
    password = next(line.split("=", 1)[1] for line in args.env_file.read_text().splitlines()
                    if line.startswith("URS_DEMO_PASSWORD="))
    clients = list(population(args.port, ssl.create_default_context(cafile=args.certificate), manifest))
    times, errors = {}, []
    operations = [
        ("login-form", lambda client: client.request("login-form", "login-form", "/login/")),
        ("login", lambda client: client.login(password)),
        ("first-reads", lambda client: client.reads("first-reads", 1)),
        ("warmup", lambda client: client.reads("warmup", 3)),
        ("warm-reads", lambda client: client.reads("warm-reads", 24)),
        ("mixed", lambda client: client.mixed()),
        ("verification", lambda client: client.verify()),
    ]
    try:
        with ThreadPoolExecutor(max_workers=len(clients)) as pool:
            for phase, operation in operations:
                started = perf_counter()
                results = [(client.username, pool.submit(operation, client)) for client in clients]
                for username, result in results:
                    try:
                        result.result()
                    except RuntimeError as exc:
                        errors.append({"phase": phase, "actor": username, "failure": str(exc)})
                times[phase] = round(perf_counter() - started, 3)
                if errors:
                    break
    finally:
        for client in clients:
            client.connection.close()
        save_json(args.output, {"workers": len(clients), "phase_seconds": times, "failures": errors,
                               "measurements": [entry for client in clients for entry in client.measurements]})
    if errors:
        raise SystemExit("Staging workload recorded failures. See the measurement file.")


def percentiles(values):
    ordered = sorted(values)
    return {name: ordered[math.ceil(fraction * len(ordered)) - 1]
            for name, fraction in (("p50", .5), ("p95", .95))} if ordered else {}


def summarize(args):
    raw = json.loads(args.measurements.read_text(encoding="utf-8-sig"))
    logged = {}
    for line in args.application_log.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("{"):
            entry = json.loads(line)
            logged[entry["request_id"]] = entry
    buckets = defaultdict(list)
    routes = defaultdict(list)
    missing = []
    for sample in raw["measurements"]:
        buckets[sample["phase"]].append(sample)
        record = logged.get(sample["request_id"])
        if record is None or (record["status"], record["method"]) != (sample["status"], sample["method"]):
            missing.append(sample["request_id"])
            continue
        sample["server_ms"] = record["duration_ms"]
        if sample["phase"] == "warm-reads":
            routes[sample["label"]].append(record["duration_ms"])
    summary = {"workers": raw["workers"], "failures": raw["failures"],
               "missing_server_measurements": len(missing), "phases": {},
               "warm_routes_server_ms": {label: {"requests": len(values), **percentiles(values)}
                                         for label, values in sorted(routes.items())}}
    for phase, samples in buckets.items():
        elapsed = raw["phase_seconds"][phase]
        summary["phases"][phase] = {
            "requests": len(samples), "duration_seconds": elapsed,
            "requests_per_second": round(len(samples) / elapsed, 2),
            "unexpected_statuses": sum(sample["status"] != sample["expected_status"] for sample in samples),
            "5xx": sum(sample["status"] >= 500 for sample in samples),
            "client_ms": percentiles(sample["client_ms"] for sample in samples),
            "server_ms": percentiles(sample["server_ms"] for sample in samples if "server_ms" in sample),
        }
    save_json(args.output, summary)
    print(json.dumps(summary, indent=2))
    if missing or raw["failures"]:
        raise SystemExit("Measurement errors require review.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="action", required=True)
    runner = modes.add_parser("run")
    runner.add_argument("--port", required=True, type=int)
    for option in ("certificate", "env-file", "manifest", "output"):
        runner.add_argument(f"--{option}", required=True, type=Path)
    reporter = modes.add_parser("summarize")
    for option in ("measurements", "application-log", "output"):
        reporter.add_argument(f"--{option}", required=True, type=Path)
    args = parser.parse_args()
    (run if args.action == "run" else summarize)(args)


if __name__ == "__main__":
    main()
