"""Run through the isolated staging web service to measure ORM query counts and plans."""

import json
import logging
import os
import sys

import django

sys.path.insert(0, "source")
django.setup()

from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from urs import policy, views
from urs.models import Audit, Course, Enrollment, Event, Role, Student, User


def login(username, password):
    client = Client(enforce_csrf_checks=True, HTTP_HOST="127.0.0.1")
    client.get("/login/", secure=True)
    response = client.post("/login/", {"username": username, "password": password}, secure=True,
                           HTTP_ORIGIN="https://127.0.0.1",
                           HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)
    if response.status_code != 302:
        raise SystemExit(f"Synthetic query probe sign-in failed with HTTP {response.status_code}.")
    return client


def plan_nodes(node):
    identity = node.get("Index Name") or node.get("Relation Name")
    yield [node["Node Type"], identity]
    for child in node.get("Plans", []):
        yield from plan_nodes(child)


def measure_plan(queryset):
    plan = json.loads(queryset.explain(format="json", analyze=True, buffers=True))[0]
    return {"nodes": list(plan_nodes(plan["Plan"])), "execution_ms": plan["Execution Time"],
            "rows": plan["Plan"]["Actual Rows"], "shared_hits": plan["Plan"].get("Shared Hit Blocks", 0),
            "shared_reads": plan["Plan"].get("Shared Read Blocks", 0)}


def main():
    if (os.getenv("URS_SYNTHETIC_WORKLOAD") != "u6-isolated"
            or os.getenv("DJANGO_SETTINGS_MODULE") != "config.settings_staging"
            or connection.settings_dict["NAME"] != "urs_stage"
            or connection.settings_dict["HOST"] != "db"):
        raise SystemExit("Use the isolated staging web service.")
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_user, pg_database_size(current_database())")
        role, database_bytes = cursor.fetchone()
    if role != "urs_app":
        raise SystemExit("The probe requires the web runtime identity.")
    logging.getLogger("urs.operations").disabled = True

    password = os.environ["URS_DEMO_PASSWORD"]
    workload = Course.objects.filter(code="U6-1-01").exists()
    lecturer = User.objects.get(username="u6-lecturer-001" if workload else "lecturer01")
    course = Course.objects.get(code="U6-1-01" if workload else "IS101")
    student_code = "LOAD-0001" if workload else "S-001"
    clients = {
        "registrar": login("registrar01", password),
        "auditor": login("auditor01", password),
        "lecturer": login(lecturer.username, password),
    }
    scenarios = [
        ("students", "registrar", "/registrar/students/"),
        ("students-one", "registrar", f"/registrar/students/?q={student_code}"),
        ("enrollments", "registrar", "/registrar/enrollments/"),
        ("grade-register", "registrar", "/registrar/grades/"),
        ("audit", "auditor", "/auditor/logs/"),
        ("roster", "lecturer", f"/lecturer/courses/{course.pk}/roster/"),
    ]
    counts = {}
    for label, actor, path in scenarios:
        with CaptureQueriesContext(connection) as queries:
            response = clients[actor].get(path, secure=True)
        if response.status_code != 200:
            raise SystemExit(f"{label} returned HTTP {response.status_code}.")
        counts[label] = len(queries)
    plans = {
        "audit-timeline": measure_plan(Audit.objects.filter(event=Event.GRADE_UPDATED)[:20]),
        "assigned-roster": measure_plan(
            views.enrollment_rows(policy.enrollments(lecturer, Role.LECTURER).filter(course=course))[:20]
        ),
    }
    print(json.dumps({"workload_seeded": workload, "runtime": role, "database_bytes": database_bytes,
                      "students": Student.objects.count(), "enrollments": Enrollment.objects.count(),
                      "audit_events": Audit.objects.count(), "counts": counts, "plans": plans}, indent=2))


main()
