"""Check the official URS submission and build its ZIP and SHA-256 receipt."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

sys.dont_write_bytecode = True
from build_submission_review import DIRECTORIES, ROOT, contents, is_private_file, require_unlinked


ARCHIVE_NAME = re.compile(r"[A-Za-z0-9-]+_[A-Za-z0-9-]+_[A-Za-z0-9-]+")
PENDING = re.compile(r"\bPENDING\b", re.IGNORECASE)
TEAM = "submission/team.json"
NAME_FIELDS = ("class_id", "group_id", "submitter_student_id")
# The group has two members.
SLOTS = ("A", "B")
MEMBERS = tuple(f"contribution/member-{slot.lower()}" for slot in SLOTS)
REQUIRED_FILES = (
    "README.md", "report.pdf", "database/schema.sql", "database/seed-data.sql",
    ".env.example", "Dockerfile", "compose.yaml", "compose.staging.yaml",
)
REQUIRED_DIRECTORIES = ("source", "tests", "evidence", "docs", "scripts", "ops", "submission")
FINAL_RUN = re.compile(r"^\|\s*Full suite \(final\)\s*\|[^|\n]*\|([^|\n]+)\|", re.MULTILINE)
FAILED_COUNT = re.compile(r"\b(\d+)\s+failed\b", re.IGNORECASE)
# Internal planning notes and agent briefs are not part of the graded submission.
EXCLUDED_PREFIXES = ("docs/plan/",)


def check_name(name):
    if not ARCHIVE_NAME.fullmatch(name):
        raise ValueError("Use ClassID_GroupID_StudentID with ASCII letters, digits or hyphens in each field.")
    return name


def load_team_name(files, override):
    if TEAM not in files:
        raise ValueError(f"{TEAM} is missing. Complete it from submission/team.example.json.")
    raw_team = files[TEAM].read_text(encoding="utf-8-sig")
    team = json.loads(raw_team)
    if not isinstance(team, dict):
        raise ValueError(f"{TEAM} must contain a JSON object.")
    if PENDING.search(raw_team) or PENDING.search(json.dumps(team)):
        raise ValueError(f"{TEAM} contains PENDING values.")
    if any(not isinstance(team.get(field), str) or not team[field].strip() for field in NAME_FIELDS):
        raise ValueError(f"Complete the class, group and submitter ID fields in {TEAM}.")
    members = team.get("members")
    if not isinstance(members, list) or sorted(
        str(member.get("slot")) for member in members if isinstance(member, dict)
    ) != list(SLOTS) or len(members) != len(SLOTS):
        raise ValueError(f"{TEAM} must list exactly the members {' and '.join(SLOTS)}.")
    return override or check_name("_".join(team[field] for field in NAME_FIELDS))


def check_required_paths(files):
    missing = [name for name in REQUIRED_FILES if name not in files]
    missing.extend(f"{directory}/" for directory in REQUIRED_DIRECTORIES
                   if not any(name.startswith(f"{directory}/") for name in files))
    if missing:
        raise ValueError(f"Missing from package: {', '.join(missing)}.")
    return "Application, report, database, documentation and evidence paths are included."


def check_contributions(files):
    problems = []
    for member in MEMBERS:
        source = files.get(f"{member}.md")
        pdf = files.get(f"{member}.pdf")
        if pdf is None:
            problems.append(f"{member}.pdf missing")
        elif source is None:
            problems.append(f"{member}.md missing")
        elif PENDING.search(source.read_text(encoding="utf-8-sig")):
            problems.append(f"{member}.md has PENDING values")
        elif pdf.stat().st_mtime_ns <= source.stat().st_mtime_ns:
            problems.append(f"{member}.pdf must be newer than its Markdown source")
    problems.extend(f"{name} is not a group member file" for name in sorted(files)
                    if name.startswith("contribution/member-")
                    and name.rsplit(".", 1)[0] not in MEMBERS)
    if problems:
        raise ValueError(". ".join(problems) + ".")
    return "Both PDFs are newer than their completed Markdown sources."


def check_video(files):
    path = files.get("demo-video-link.txt")
    if path is None:
        raise ValueError("demo-video-link.txt is missing.")
    link = path.read_text(encoding="utf-8-sig").strip()
    if (PENDING.search(link) or link.count("https://") != 1
            or not re.fullmatch(r'https://[^\s<>"\\]+', link) or not urlsplit(link).hostname):
        raise ValueError("Put one HTTPS URL on its own in demo-video-link.txt and remove PENDING.")
    return "Exactly one HTTPS URL."


def check_report(files, team_ready):
    team_source = TEAM if TEAM in files else "submission/team.example.json"
    for name in ("scripts/build_report.py", "docs/report.md", team_source):
        if name not in files:
            raise ValueError(f"{name} is missing from the safe file list.")
    result = subprocess.run(
        [sys.executable, "-B", "scripts/build_report.py", "--check", "--no-write"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if result.returncode == 0:
        return result.stdout.strip()
    # build_report.py reserves exit 3 for a valid report blocked only by team placeholders.
    if result.returncode == 3 and not team_ready:
        return "Page count and headings pass. Team placeholders block the strict check."
    detail = " ".join(result.stderr.strip().splitlines())
    raise ValueError(detail or f"Report check exited with code {result.returncode}.")


def check_verification(files):
    runs = sorted(name for name in files if re.fullmatch(r"evidence/final/[^/]+/verification\.md", name))
    if not runs:
        raise ValueError("No evidence/final/*/verification.md found.")
    latest = runs[-1]
    verification = files[latest].read_text(encoding="utf-8-sig")
    final_rows = FINAL_RUN.findall(verification)
    counts = FAILED_COUNT.findall(final_rows[0] if len(final_rows) == 1 else verification)
    if len(final_rows) > 1 or counts != ["0"]:
        raise ValueError(f"{latest} must report zero failures for the final run.")
    return f"{latest} reports 0 failed."


def check_archive_files(files):
    if any(is_private_file(Path(name)) for name in files):
        raise ValueError("The archive includes a private file.")
    return "No private environment files, keys, dumps, caches or links in the file list."


def git_status():
    try:
        result = subprocess.run(["git", "--no-optional-locks", "status", "--porcelain"],
                                cwd=ROOT, capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return "WARN", "Unable to check whether the working tree is clean."
    if result.stdout.strip():
        return "WARN", "Working tree has changes. The package includes the working files."
    return "PASS", "Working tree is clean."


def preflight(override):
    rows = []

    def record(label, check, *args):
        try:
            detail = check(*args)
        except (OSError, ValueError) as error:
            rows.append((label, "FAIL", str(error)))
            return None
        rows.append((label, "PASS", detail))
        return detail

    files = {}

    def collect_files():
        files.update((name, path) for path, name in contents(ROOT, (*DIRECTORIES, "submission"))
                     if not name.startswith(EXCLUDED_PREFIXES))
        return check_archive_files(files)

    record("Archive file safety", collect_files)
    record("Required application paths", check_required_paths, files)
    if override is not None:
        override = record("Archive name override", check_name, override)
    name = record("Team data and archive name", load_team_name, files, override)
    record("Contribution PDFs", check_contributions, files)
    record("Demo video link", check_video, files)
    record("Report check", check_report, files, name is not None)
    record("Latest final verification", check_verification, files)
    rows.append(("Git status", *git_status()))

    print(f"{'Check':<28}  {'Result':<6}  Details")
    print(f"{'-' * 28}  {'-' * 6}  {'-' * 7}")
    for label, status, detail in rows:
        print(f"{label:<28}  {status:<6}  {detail}")
    return name, files, all(status != "FAIL" for _, status, _ in rows)


def build(name, files):
    output = ROOT / "output"
    if output.is_symlink() or output.is_junction():
        raise ValueError("output/ must be a regular directory.")
    output.mkdir(exist_ok=True)
    archive = output / f"{name}.zip"
    receipt = output / f"{name}.sha256"
    created = []
    try:
        with archive.open("xb") as destination:
            created.append(archive)
            with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=6) as package:
                for relative, source in files.items():
                    require_unlinked(ROOT, source)
                    package.write(source, f"{name}/{relative}")
        with ZipFile(archive) as package:
            corrupt = package.testzip()
            if corrupt is not None:
                raise ValueError(f"Archive integrity check failed for {corrupt}.")
        with archive.open("rb") as source:
            checksum = hashlib.file_digest(source, "sha256").hexdigest()
        with receipt.open("x", encoding="ascii", newline="\n") as destination:
            created.append(receipt)
            destination.write(f"{checksum}  {archive.name}\n")
    except (OSError, ValueError, BadZipFile):
        for path in reversed(created):
            path.unlink()
        raise

    print(f"Archive: {archive.relative_to(ROOT)}")
    print(f"Files: {len(files)}")
    print(f"SHA-256: {checksum}")
    print(f"Receipt: {receipt.relative_to(ROOT)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", help="Override the archive name and root folder.")
    parser.add_argument("--preflight-only", action="store_true", help="Check readiness without writing any files.")
    args = parser.parse_args()
    name, files, passed = preflight(args.name)
    if not passed:
        return 1
    if not args.preflight_only:
        try:
            build(name, files)
        except (OSError, ValueError, BadZipFile) as error:
            parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
