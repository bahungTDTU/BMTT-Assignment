"""Execute through the trusted setup service on an isolated synthetic staging database."""

import json
import os
import random
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import connection, transaction

from urs.models import (
    AcademicTerm, Audit, CatalogCourse, Course, Enrollment, EnrollmentStatus, Event, Grade,
    GradeRevision, Membership, Result, RevisionSource, Role, Student, Teaching, TermPhase, User,
)


def seed():
    if (os.getenv("URS_SYNTHETIC_WORKLOAD") != "u6-isolated"
            or settings.SETTINGS_MODULE != "config.settings_staging"
            or connection.settings_dict["NAME"] != "urs_stage"
            or connection.settings_dict["HOST"] != "db"):
        raise SystemExit("Refused. Use the isolated staging setup workflow for this synthetic fixture.")
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_user")
        if cursor.fetchone()[0] != "urs_owner":
            raise SystemExit("Use the isolated staging database owner.")

    seed_number = int(os.environ["URS_WORKLOAD_SEED"])
    randomizer = random.Random(seed_number)
    password = os.environ["URS_DEMO_PASSWORD"]
    if len(password) < 24 or not User.objects.filter(username="student01", student__code="S-001").exists():
        raise SystemExit("Load the normal synthetic demo into a fresh staging project first.")
    if User.objects.filter(username__startswith="u6-").exists() or Course.objects.filter(code__startswith="U6-").exists():
        raise SystemExit("Workload fixture already exists. Start a new staging project for another seed.")

    with transaction.atomic():
        people = {Role.STUDENT: [], Role.LECTURER: [], Role.REGISTRAR: [], Role.AUDITOR: []}
        for role, count in ((Role.STUDENT, 1000), (Role.LECTURER, 50), (Role.REGISTRAR, 2), (Role.AUDITOR, 2)):
            login_count = 4 if role == Role.STUDENT else 2
            people[role] = User.objects.bulk_create([
                User(username=f"u6-{role.name.lower()}-{index:03d}",
                     password=make_password(password if index <= login_count else None))
                for index in range(1, count + 1)
            ])
            Membership.objects.bulk_create([Membership(user=user, role_id=role) for user in people[role]])
        students = Student.objects.bulk_create([
            Student(user=user, code=f"LOAD-{index:04d}", full_name=f"Sample Student {index:04d}",
                    program="Sample Computing", email=f"example{index}@staging.invalid")
            for index, user in enumerate(people[Role.STUDENT], start=1)
        ])
        terms = [
            AcademicTerm.objects.create(code="U6-F26", label="Sample Autumn 2026",
                                        starts_on=date(2026, 9, 1), ends_on=date(2026, 12, 20),
                                        phase=TermPhase.ACTIVE),
            AcademicTerm.objects.create(code="U6-S27", label="Sample Spring 2027",
                                        starts_on=date(2027, 1, 15), ends_on=date(2027, 5, 31)),
        ]
        catalog = CatalogCourse.objects.bulk_create([
            CatalogCourse(code=f"U6-CAT-{index:02d}", title=f"Sample Subject {index:02d}")
            for index in range(1, 51)
        ])
        courses = Course.objects.bulk_create([
            Course(code=f"U6-{term_index + 1}-{index + 1:02d}", title=item.title,
                   catalog=item, term=term, section="01")
            for term_index, term in enumerate(terms) for index, item in enumerate(catalog)
        ])
        lecturers = people[Role.LECTURER]
        teacher_by_course = {course.pk: lecturers[index % len(lecturers)]
                             for index, course in enumerate(courses)}
        Teaching.objects.bulk_create([
            Teaching(lecturer=teacher_by_course[course.pk], course=course) for course in courses
        ])
        offsets = (0, 1, 17, 28, 49)
        enrollments = Enrollment.objects.bulk_create([
            Enrollment(student=student, course=courses[(index + offset) % len(courses)],
                       status=EnrollmentStatus.WITHDRAWN if index >= 4 and (index + offset) % 17 == 0
                       else EnrollmentStatus.ACTIVE)
            for index, student in enumerate(students) for offset in offsets
        ])
        grades = Grade.objects.bulk_create([
            Grade(enrollment=enrollment, score=Decimal(randomizer.randint(500, 1000)) / 100,
                  updated_by=teacher_by_course[enrollment.course_id])
            for index, enrollment in enumerate(enrollments) if index < 20 or index % 4 != 0
        ])
        GradeRevision.objects.bulk_create([
            GradeRevision(grade=grade, revision=1, score=grade.score, recorded_by_id=grade.updated_by_id,
                          recorded_at=grade.updated_at, source=RevisionSource.BASELINE)
            for grade in grades
        ])
        Audit.objects.bulk_create([
            Audit(event=Event.GRADE_UPDATED, actor_id=grade.updated_by_id, role=Role.LECTURER,
                  target="grade", target_id=grade.pk, result=Result.SUCCESS, reason="SYNTHETIC_WORKLOAD")
            for _ in range(4) for grade in grades
        ])
        course_ids = [courses[0].pk, courses[1].pk]
        grade_ids = [grades[0].pk, grades[len(offsets)].pk]
        assert list(Grade.objects.filter(pk__in=grade_ids).order_by("pk").values_list(
            "enrollment__course_id", flat=True)) == course_ids

    print(json.dumps({
        "seed": seed_number, "students": len(students), "lecturers": len(lecturers), "courses": len(courses),
        "enrollments": len(enrollments), "withdrawn": sum(
            enrollment.status == EnrollmentStatus.WITHDRAWN for enrollment in enrollments),
        "grades": len(grades), "audit_seed": 4 * len(grades),
        "course_ids": course_ids, "grade_ids": grade_ids,
    }))


seed()
