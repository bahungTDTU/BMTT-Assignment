# Task C7: Official submission package and preflight

Read `AGENTS.md` first. This task depends on C5 and C6.

## Required layout (from the assignment)

```
ClassID_GroupID_StudentID/
├── README.md
├── report.pdf
├── source/
├── database/schema.sql
├── database/seed-data.sql
├── tests/
├── evidence/
├── contribution/member-a.pdf
├── contribution/member-b.pdf
├── contribution/member-c.pdf
└── demo-video-link.txt
```

Extra folders already in the repo (`docs/`, `scripts/`, `ops/`, `Dockerfile`, compose files, `.env.example`, `submission/`) are needed to run the app, so include them as well.

## Work

Create `scripts/build_submission.py`, reusing the safe file filtering in `scripts/build_submission_review.py`: no `.env`, keys, dumps, caches or symlinks.

1. The script derives the archive name from `submission/team.json` as `{class_id}_{group_id}_{submitter_student_id}`, or takes it from `--name`. Validate the name against `^[A-Za-z0-9-]+_[A-Za-z0-9-]+_[A-Za-z0-9-]+$`.
2. Run a **preflight** before writing anything. Print a PASS/FAIL table and exit non-zero on any FAIL:
   - every required path above exists;
   - `team.json` has no `PENDING`;
   - `demo-video-link.txt` contains exactly one `https://` URL and no `PENDING`;
   - all three member PDFs exist and are newer than their `.md` sources;
   - `python scripts/build_report.py --check` passes;
   - no `.env*` file except `.env.example`, and no `*.pem` or `*.key` files are included;
   - `git status --porcelain` is empty, as a warning only, so the package matches a commit;
   - the latest `evidence/final/*/verification.md` reports 0 failed.
3. Write `output/<name>.zip`, verify it with `testzip`, and print the file count and SHA-256. Write a receipt `output/<name>.sha256`.
4. Add `--preflight-only`.
5. Update the README "Submission map" section with the commands.

## Acceptance criteria

- `python scripts/build_submission.py --preflight-only` runs now and FAILs on exactly the human-owned items: team data, contribution PDFs and video link. Every technical item PASSes.
- A dry run with temporary dummy inputs produces a ZIP with the correct root folder and layout. Remove all temporary inputs and output afterwards.
