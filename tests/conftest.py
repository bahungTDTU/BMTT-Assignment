import secrets
from types import SimpleNamespace

import pytest
from django.contrib.auth.hashers import make_password
from django.db import connection
from django.test import Client

from urs.models import (
    Course, Enrollment, Grade, GradeRevision, Membership, RevisionSource, Role, RoleDefinition,
    Student, Teaching, User,
)


@pytest.fixture(scope="session")
def password():
    return secrets.token_urlsafe(32)


@pytest.fixture(scope="session")
def password_hash(password):
    return make_password(password)


@pytest.fixture
def setup_cursor(db):
    assert connection.settings_dict["NAME"].startswith("test_urs_test_control")
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = 'urs_app'")
        if cursor.fetchone() is None:
            cursor.execute("CREATE ROLE urs_app LOGIN NOINHERIT")
        yield cursor


@pytest.fixture
def sample(db, password, password_hash):
    for role in Role:
        RoleDefinition.objects.create(code=role)

    def account(username, *roles, active=True):
        user = User.objects.create(username=username, password=password_hash, is_active=active)
        for role in roles:
            Membership.objects.create(user=user, role_id=role)
        return user

    s1 = account("student01", Role.STUDENT)
    s2 = account("student02", Role.STUDENT)
    l1 = account("lecturer01", Role.LECTURER)
    l2 = account("lecturer02", Role.LECTURER)
    registrar = account("registrar01", Role.REGISTRAR)
    auditor = account("auditor01", Role.AUDITOR)
    admin = account("admin01", Role.ADMIN)
    disabled = account("disabled01", Role.STUDENT, active=False)
    multi = account("dual01", Role.ADMIN, Role.LECTURER)
    p1 = Student.objects.create(user=s1, code="S001", full_name="Avery Example", program="Computing")
    p2 = Student.objects.create(user=s2, code="S002", full_name="Robin Example", program="Computing")
    c1 = Course.objects.create(code="IS101", title="Information Security")
    c2 = Course.objects.create(code="DB201", title="Databases")
    c3 = Course.objects.create(code="NW110", title="Networks")
    Teaching.objects.bulk_create([Teaching(lecturer=l1, course=c1),
                                 Teaching(lecturer=l2, course=c2),
                                 Teaching(lecturer=multi, course=c1)])
    e1 = Enrollment.objects.create(student=p1, course=c1)
    e2 = Enrollment.objects.create(student=p2, course=c2)
    fresh = Enrollment.objects.create(student=p2, course=c1)
    g1 = Grade.objects.create(enrollment=e1, score="8.25", updated_by=l1)
    g2 = Grade.objects.create(enrollment=e2, score="7.50", updated_by=l2)
    GradeRevision.objects.bulk_create([
        GradeRevision(grade=grade, revision=grade.revision, score=grade.score,
                      recorded_by=grade.updated_by, recorded_at=grade.updated_at, source=RevisionSource.BASELINE)
        for grade in (g1, g2)
    ])
    return SimpleNamespace(password=password, s1=s1, s2=s2, l1=l1, l2=l2, registrar=registrar,
                           auditor=auditor, admin=admin, disabled=disabled, multi=multi, p1=p1, p2=p2,
                           c1=c1, c2=c2, c3=c3, e1=e1, e2=e2, fresh=fresh, g1=g1, g2=g2)


def post(client, path, fields=None):
    return client.post(path, fields or {}, HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)


@pytest.fixture
def sign(sample):
    def login(actor):
        client = Client(enforce_csrf_checks=True)
        client.get("/login/")
        response = post(client, "/login/", {"username": actor.username, "password": sample.password})
        assert response.status_code == 302
        return client
    return login
