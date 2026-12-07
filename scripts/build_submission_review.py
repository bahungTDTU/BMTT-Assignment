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
IGNORED_NAMES = {".cache", ".git", ".local", ".mypy_cache", ".pytest_cache", ".ruff_cache",
                 ".venv", "__pycache__", "node_modules", "collected-static"}
PRIVATE_SUFFIXES = {".bak", ".backup", ".dump", ".har", ".key", ".log", ".p12", ".pem", ".pfx",
                    ".pgdump", ".pyc", ".pyo", ".sqlite", ".sqlite3", ".zip"}


def is_private_file(path):
    return (path.suffix.lower() in PRIVATE_SUFFIXES
            or path.name.lower().startswith(".env") and path.name != ".env.example")


def require_unlinked(root, path):
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink() or part.is_junction():
            raise ValueError(f"Unsafe archive source: {path.relative_to(root).as_posix()}")


def contents(root=ROOT, directories=DIRECTORIES):
    def collect(path):
        if path.name.lower() in IGNORED_NAMES or is_private_file(path):
            return
        require_unlinked(root, path)
        if path.is_dir():
            for child in path.iterdir():
                yield from collect(child)
        elif path.is_file():
            yield path, path.relative_to(root).as_posix()

    files = []
    for name in (*ROOT_FILES, *directories):
        files.extend(collect(root / name))
    yield from sorted(set(files))


def build(archive, archive_root=ARCHIVE_ROOT):
    files = list(contents())
    missing = set(ROOT_FILES) - {relative for _, relative in files}
    if missing:
        raise ValueError(f"Missing review files: {', '.join(sorted(missing))}")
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
