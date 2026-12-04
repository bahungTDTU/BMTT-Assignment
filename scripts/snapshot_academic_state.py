"""Run with manage.py shell in an isolated URS upgrade fixture."""

import hashlib
import json

from django.db import connection

from urs.models import Audit, Course, Enrollment, Grade, Membership, Student, Teaching, User


def main():
    database = connection.settings_dict["NAME"]
    if not database.startswith("urs_upgrade_"):
        raise SystemExit("Use a disposable database whose name starts with urs_upgrade_.")

    snapshots = {
        "accounts": (User, ["id", "username", "is_active", "auth_epoch"]),
        "membership": (Membership, ["id", "user_id", "role_id", "assigned_by_id"]),
        "students": (Student, ["id", "user_id", "code", "full_name", "program", "email", "phone", "address"]),
        "courses": (Course, ["id", "code", "title"]),
        "teaching": (Teaching, ["id", "lecturer_id", "course_id"]),
        "enrollment": (Enrollment, ["id", "student_id", "course_id", "status", "created_at"]),
        "grades": (Grade, ["id", "enrollment_id", "score", "updated_by_id", "created_at", "updated_at"]),
        "audit": (Audit, ["id", "occurred_at", "actor_id", "event", "target", "target_id", "result", "role", "reason"]),
    }
    for label, (model, fields) in snapshots.items():
        rows = list(model.objects.order_by("pk").values_list(*fields))
        payload = json.dumps(rows, default=str, separators=(",", ":")).encode()
        print(f"{label} rows={len(rows)} sha256={hashlib.sha256(payload).hexdigest()}")


main()
