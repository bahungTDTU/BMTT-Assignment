from pathlib import Path
import os

import psycopg
import pytest
from django.db import connection
from psycopg import sql


@pytest.fixture
def runtime_connection(transactional_db):
    database = connection.settings_dict
    assert database["NAME"].startswith("test_urs_test_control")
    password = os.environ["URS_APP_PASSWORD"]
    with connection.cursor() as owner:
        owner.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", ["urs_app"])
        if owner.fetchone() is None:
            owner.execute("CREATE ROLE urs_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
                          "NOREPLICATION NOBYPASSRLS NOINHERIT")
        # The test runs on an isolated cluster or an explicitly designated test database.
        # A local demo principal may already use this same supplied password.
        owner.execute(sql.SQL("ALTER ROLE urs_app PASSWORD {}").format(sql.Literal(password)))
        owner.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(
            sql.Identifier(database["NAME"])))
        owner.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO urs_app").format(
            sql.Identifier(database["NAME"])))
        grant_file = Path(__file__).resolve().parents[1] / "database" / "permissions.sql"
        owner.execute(grant_file.read_text(encoding="utf-8"))
    with psycopg.connect(dbname=database["NAME"], host=database["HOST"], port=database["PORT"],
                         user="urs_app", password=password) as runtime:
        yield runtime


def test_T22_runtime_can_append_and_read_audit_only(runtime_connection):
    with runtime_connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO urs_audit (occurred_at,event,target,result,role,reason) "
            "VALUES (CURRENT_TIMESTAMP,%s,%s,%s,%s,%s) RETURNING id",
            ["LOGIN_FAILURE", "session", "FAILURE", "", "TEST_RECORD"],
        )
        row_id = cursor.fetchone()[0]
        cursor.execute("SELECT result, reason FROM urs_audit WHERE id = %s", [row_id])
        assert cursor.fetchone() == ("FAILURE", "TEST_RECORD")
        for permission in ["UPDATE", "DELETE", "TRUNCATE"]:
            cursor.execute("SELECT has_table_privilege(current_user, %s, %s)",
                           ["urs_audit", permission])
            assert cursor.fetchone() == (False,)


def test_T33_runtime_is_not_owner_or_schema_creator(runtime_connection):
    with runtime_connection.cursor() as cursor:
        cursor.execute("SELECT current_user, rolsuper, rolcreatedb, rolcreaterole, rolbypassrls, "
                       "rolreplication, pg_has_role(current_user, 'urs_owner', 'MEMBER'), "
                       "has_schema_privilege(current_user, 'public', 'CREATE'), "
                       "has_database_privilege(current_user, current_database(), 'TEMP') "
                       "FROM pg_roles WHERE rolname = current_user")
        assert cursor.fetchone() == ("urs_app", False, False, False, False, False, False, False, False)
        cursor.execute("SELECT tableowner FROM pg_tables WHERE schemaname = 'public' "
                       "AND tablename LIKE 'urs_%' GROUP BY tableowner")
        assert cursor.fetchall() == [("urs_owner",)]
        cursor.execute("SELECT has_table_privilege('urs_grade', 'DELETE'), "
                       "has_column_privilege('urs_student', 'user_id', 'UPDATE'), "
                       "has_column_privilege('urs_grade', 'score', 'UPDATE'), "
                       "has_table_privilege('urs_course', 'INSERT')")
        assert cursor.fetchone() == (False, False, True, False)


def test_T52_runtime_quota_and_account_epoch_grants_are_scoped(runtime_connection):
    with runtime_connection.cursor() as cursor:
        cursor.execute("SELECT has_table_privilege('urs_loginattemptwindow', 'INSERT'), "
                       "has_column_privilege('urs_loginattemptwindow', 'attempts', 'UPDATE'), "
                       "has_column_privilege('urs_loginattemptwindow', 'expires_at', 'UPDATE'), "
                       "has_table_privilege('urs_loginattemptwindow', 'DELETE'), "
                       "has_column_privilege('urs_user', 'auth_epoch', 'UPDATE')")
        assert cursor.fetchone() == (True, True, False, False, True)
