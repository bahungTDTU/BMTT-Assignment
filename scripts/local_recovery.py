"""Back up, restore or compare the synthetic local staging database."""

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / ".local"
LEGACY_TABLES = {
    "django_migrations": "id",
    "urs_user": "id",
    "urs_roledefinition": "code",
    "urs_membership": "id",
    "urs_student": "id",
    "urs_academicterm": "id",
    "urs_catalogcourse": "id",
    "urs_course": "id",
    "urs_teaching": "id",
    "urs_enrollment": "id",
    "urs_grade": "id",
    "urs_graderevision": "id",
    "urs_audit": "id",
}
TABLES = {
    **LEGACY_TABLES,
    "urs_totpfactor": "user_id",
    "urs_recoverycode": "id",
}
PSQL = ["psql", "-X", "-qAt", "-v", "ON_ERROR_STOP=1", "-U", "urs_owner", "-d", "urs_stage"]


def compose(args):
    endpoint = subprocess.check_output(
        ["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
        text=True, cwd=ROOT,
    ).strip()
    if any(value and not value.startswith(("npipe://", "unix://"))
           for value in (endpoint, os.getenv("DOCKER_HOST"))):
        raise ValueError("Use a local Docker daemon for the staging drill.")
    return ["docker", "compose", "-f", str(ROOT / "compose.staging.yaml"),
            "--env-file", str(args.env_file.resolve()), "-p", args.project]


def sql(command, query):
    return subprocess.check_output(
        [*command, "exec", "-T", "db", *PSQL], input=query.encode(), cwd=ROOT,
    )


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def backup(command, archive, checksum):
    if archive.exists() or checksum.exists():
        raise ValueError("Choose a new archive path.")
    stream = open(archive, "xb", opener=lambda path, flags: os.open(path, flags, 0o600))
    try:
        with stream:
            subprocess.run(
                [*command, "exec", "-T", "db", "pg_dump", "-U", "urs_owner", "-d", "urs_stage",
                 "--format=custom", "--no-acl", "--no-owner",
                 "--exclude-table-data=public.django_session",
                 "--exclude-table-data=public.urs_loginattemptwindow",
                 "--exclude-table-data=public.urs_trackedsession",
                 "--exclude-table-data=public.urs_identitychallenge",
                 "--exclude-table-data=public.urs_enrollmentpreview"],
                stdout=stream, check=True, cwd=ROOT,
            )
        sha256 = digest(archive)
        with checksum.open("x", encoding="ascii") as record:
            record.write(f"{sha256}\n")
    except (OSError, subprocess.CalledProcessError, KeyboardInterrupt):
        archive.unlink()
        raise
    print(f"Backup completed. Size {archive.stat().st_size} bytes, SHA-256 {sha256}.")


def restore(command, archive, checksum):
    if digest(archive) != checksum.read_text(encoding="ascii").strip():
        raise ValueError("Archive checksum verification failed.")
    subprocess.run([*command, "up", "-d", "--build", "--wait", "--wait-timeout", "90", "db"],
                   check=True, cwd=ROOT)
    empty = sql(command, """SELECT NOT EXISTS (
        SELECT FROM pg_class WHERE relnamespace = 'public'::regnamespace
        AND relkind IN ('r', 'p', 'S', 'v', 'm', 'f')
    );""").strip()
    if empty != b"t":
        raise ValueError("Restore requires an empty staging database. Use a new project and volume.")
    with archive.open("rb") as stream:
        subprocess.run(
            [*command, "exec", "-T", "db", "pg_restore", "-U", "urs_owner", "-d", "urs_stage",
             "--single-transaction", "--exit-on-error", "--no-owner", "--no-privileges"],
            stdin=stream, check=True, cwd=ROOT,
        )
    print("Archive restored. Run the staging setup service to provision runtime access and apply grants.")


def snapshot(command, *, legacy_schema=False):
    tables = LEGACY_TABLES if legacy_schema else TABLES
    queries = ["BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;",
               "SET LOCAL TIME ZONE 'UTC';", "SET LOCAL DateStyle TO 'ISO, YMD';"]
    for table, ordering in tables.items():
        queries.extend([
            f"SELECT '{table}';",
            f"SELECT row_to_json(r)::text FROM public.{table} AS r ORDER BY {ordering};",
        ])
    queries.append("COMMIT;")
    results = sql(command, "\n".join(queries)).splitlines()
    markers = [index for index, line in enumerate(results) if line.decode() in tables]
    if [results[index].decode() for index in markers] != list(tables):
        raise ValueError("Could not read the expected staging tables.")
    for start, end in zip(markers, [*markers[1:], len(results)]):
        values = results[start + 1:end]
        sha256 = hashlib.sha256(b"\n".join(values)).hexdigest()
        print(f"{results[start].decode()} rows={len(values)} sha256={sha256}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Isolated Compose project starting with urs-stage-.")
    parser.add_argument("--env-file", required=True, type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("backup", "restore"):
        actions.add_parser(action).add_argument("archive", type=Path)
    actions.add_parser("snapshot").add_argument("--legacy-schema", action="store_true",
                                                help="Fingerprint only the 13 pre-U8A tables.")
    args = parser.parse_args()
    if not re.fullmatch(r"urs-stage-[a-z0-9][a-z0-9_-]*", args.project):
        parser.error("Choose an isolated urs-stage-* project.")
    try:
        command = compose(args)
        if args.action == "snapshot":
            snapshot(command, legacy_schema=args.legacy_schema)
            return
        archive = args.archive.resolve()
        if not archive.is_relative_to(PRIVATE.resolve()) or archive.suffix != ".dump":
            parser.error("Choose a .dump archive inside the workspace's ignored .local directory.")
        checksum = archive.with_suffix(".dump.sha256")
        operation = backup if args.action == "backup" else restore
        operation(command, archive, checksum)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Staging recovery stopped. {exc}")


if __name__ == "__main__":
    main()
