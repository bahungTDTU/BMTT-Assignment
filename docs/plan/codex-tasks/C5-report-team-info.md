# Task C5: Report group information, contribution summary and compliance check

Read `AGENTS.md` first. This task depends on C4.

## Work

1. Create `submission/team.example.json`, which is committed:

   ```json
   {
     "class_id": "PENDING",
     "group_id": "PENDING",
     "submitter_student_id": "PENDING",
     "members": [
       {"slot": "A", "name": "PENDING", "student_id": "PENDING", "responsibility": "Threat modeling and access-control design", "summary": "PENDING"},
       {"slot": "B", "name": "PENDING", "student_id": "PENDING", "responsibility": "Authentication, authorization, and implementation", "summary": "PENDING"},
       {"slot": "C", "name": "PENDING", "student_id": "PENDING", "responsibility": "Database security, testing, and audit logging", "summary": "PENDING"}
     ]
   }
   ```

   The team copies it to `submission/team.json`. The real file is also submitted, so it must not be gitignored. Do **not** fill in any real values.
2. Extend `scripts/build_report.py` so that it:
   - reads `submission/team.json` if present, otherwise the example;
   - renders a title block with the class, group and member table, and an **"Individual contribution summary"** section built from `members[].summary`;
   - prints a clear warning and keeps `PENDING` visible in the PDF when any value is still `PENDING`;
   - supports `--check`, which fails (non-zero exit) when any of the following holds:
     - the body page count, excluding appendices, is outside 5–10;
     - any required section heading is missing: Title/group information, System overview, Threat model, Access-control matrix, Security architecture, Implementation, Database security, Test plan and results, Remaining risks, Conclusion, References, Individual contribution summary;
     - `PENDING` remains.
   Use `pypdf` (add it to a dev or report requirements note in the script docstring, not to runtime `source/requirements.txt`) or ReportLab page tracking to count pages.
3. Update `docs/report.md`: add the group placeholder and the contribution summary section, and remove the sentence saying the identifiers "await team confirmation" (the PDF now shows `PENDING` instead). Make sure the access-control policy explanation stays within 2 pages, as the assignment requires.
4. Rebuild `report.pdf`. Render each page to PNG under `evidence/final/<date>/report-pages/` and look at every page for overflow or clipped tables.

## Acceptance criteria

- `python scripts/build_report.py` produces `report.pdf` with 5–10 body pages.
- `python scripts/build_report.py --check` currently fails **only** because of `PENDING` team values. It passes after a test run that uses a temporary `team.json` with dummy values; delete that temporary file afterwards.
- No real personal data has been invented.
