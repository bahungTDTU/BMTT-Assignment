"""Build a local URS review ZIP without development state or private artifacts."""

import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ROOT = "URS_U7_REVIEW"
ROOT_FILES = (
    ".dockerignore", ".env.example", ".gitattributes", ".gitignore", "Dockerfile", "README.md",
    "compose.yaml", "compose.staging.yaml", "demo-video-link.txt", "pytest.ini", "report.pdf",
)
DIRECTORIES = (".github/workflows", "contribution", "database", "docs", "evidence",
               "ops", "scripts", "source", "tests")
IGNORED_NAMES = {".git", ".local", ".venv", ".pytest_cache", "__pycache__", "node_modules", "collected-static"}
PRIVATE_SUFFIXES = {".bak", ".dump", ".har", ".key", ".log", ".p12", ".pem", ".pfx",
                    ".pyc", ".pyo", ".sqlite", ".sqlite3", ".zip"}


def contents():
    files = [ROOT / name for name in ROOT_FILES]
    for directory in DIRECTORIES:
        files.extend(item for item in (ROOT / directory).rglob("*") if item.is_file())
    for file in sorted(set(files)):
        relative = file.relative_to(ROOT)
        if (IGNORED_NAMES.intersection(relative.parts) or file.suffix.lower() in PRIVATE_SUFFIXES
                or file.name.startswith(".env") and file.name != ".env.example"):
            continue
        if file.is_symlink() or not file.resolve().is_relative_to(ROOT):
            raise ValueError(f"Unsafe archive source: {relative.as_posix()}")
        yield file, relative.as_posix()


def build(archive, archive_root=ARCHIVE_ROOT):
    files = list(contents())
    archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=6) as package:
        for file, relative in files:
            package.write(file, f"{archive_root}/{relative}")
    with ZipFile(archive) as package:
        if package.testzip() is not None:
            raise ValueError("Archive integrity check failed.")
    with archive.open("rb") as file:
        checksum = hashlib.file_digest(file, "sha256").hexdigest()
    print(f"Review archive: {archive}")
    print(f"Files: {len(files)}")
    print(f"SHA-256: {checksum}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output/URS_U7_REVIEW.zip")
    parser.add_argument("--archive-root", choices=(ARCHIVE_ROOT, "URS_V3_REVIEW", "URS_V4_REVIEW"), default=ARCHIVE_ROOT)
    args = parser.parse_args()
    try:
        build(args.output, args.archive_root)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
