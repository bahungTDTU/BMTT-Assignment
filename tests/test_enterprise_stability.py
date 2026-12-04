from uuid import uuid4

import pytest
from django.contrib.sessions.backends.db import SessionStore
from django.core.management import CommandError
from django.db import OperationalError, connection
from django.urls import reverse
from psycopg import sql

from urs.management.commands.setup_urs import Command
from urs.models import Audit, Event


def test_E_DB_01_setup_rejects_preexisting_runtime_membership(setup_cursor, password):
    group = sql.Identifier(f"urs_test_group_{uuid4().hex}")
    setup_cursor.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(group))
    setup_cursor.execute(sql.SQL("GRANT {} TO urs_app").format(group))

    with pytest.raises(CommandError, match="must not have PostgreSQL role memberships"):
        Command().configure_runtime(password)


def test_E_DB_02_setup_rejects_runtime_object_ownership(setup_cursor, password):
    table = sql.Identifier("public", f"urs_test_table_{uuid4().hex}")
    setup_cursor.execute(sql.SQL("CREATE TABLE {} (id integer)").format(table))
    setup_cursor.execute(sql.SQL("ALTER TABLE {} OWNER TO urs_app").format(table))

    with pytest.raises(CommandError, match="must not own the database or its objects"):
        Command().configure_runtime(password)


def test_E_DB_03_setup_replaces_old_database_grants(setup_cursor, password):
    database = connection.settings_dict["NAME"]
    setup_cursor.execute(sql.SQL("GRANT CREATE, TEMP ON DATABASE {} TO urs_app")
                         .format(sql.Identifier(database)))
    privileges = """
        SELECT has_database_privilege('urs_app', current_database(), 'CONNECT'),
               has_database_privilege('urs_app', current_database(), 'CREATE'),
               has_database_privilege('urs_app', current_database(), 'TEMP')
    """
    setup_cursor.execute(privileges)
    assert setup_cursor.fetchone()[1:] == (True, True)

    Command().configure_runtime(password)

    setup_cursor.execute(privileges)
    assert setup_cursor.fetchone() == (True, False, False)


def test_E_DB_04_setup_rejects_incompatible_runtime_login_attributes(setup_cursor, password):
    setup_cursor.execute("ALTER ROLE urs_app NOLOGIN")

    with pytest.raises(CommandError, match="requires LOGIN and restricted role attributes"):
        Command().configure_runtime(password)


def test_E_WEB_01_csrf_denial_is_audited_and_never_cached(sample, sign):
    client = sign(sample.l1)
    grade_url = reverse("edit_grade", args=[sample.g1.pk])
    response = client.post(grade_url, {"score": "9.20"})

    assert response.status_code == 403
    assert "no-store" in response.get("Cache-Control", "")
    assert response["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in response["Content-Security-Policy"]
    sample.g1.refresh_from_db()
    assert str(sample.g1.score) == "8.25"
    assert Audit.objects.filter(actor=sample.l1, event=Event.GRADE_MODIFICATION_DENIED,
                                target_id=sample.g1.pk, reason="CSRF_FAILED").exists()


def test_E_WEB_02_server_error_renders_without_session_lookup(sample, sign, monkeypatch):
    client = sign(sample.s1)
    client.raise_request_exception = False

    def session_unavailable(self):
        raise OperationalError("synthetic-session-storage-failure")

    monkeypatch.setattr(SessionStore, "load", session_unavailable)
    response = client.get(reverse("my_profile"))

    assert response.status_code == 500
    assert b"Service temporarily unavailable" in response.content
    assert b"synthetic-session-storage-failure" not in response.content
    assert b"student01" not in response.content
    assert "no-store" in response.get("Cache-Control", "")


def test_E_WEB_03_not_found_response_never_caches_identity(sample, sign):
    response = sign(sample.s1).get("/unmatched-workspace-path/")

    assert response.status_code == 404
    assert "no-store" in response.get("Cache-Control", "")
