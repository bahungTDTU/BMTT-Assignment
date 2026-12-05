# Task C9: Independent compliance review (read-only)

Read `AGENTS.md` first. Run with `--sandbox read-only`, except for writing the single output file. **Do not change any file other than `docs/plan/review-report.md`.**

## Work

Audit the repository against the checklist in `docs/plan/remaining-work.md` §5, item by item. For each item, record:

| Item | Verdict (PASS / FAIL / PENDING-HUMAN) | Evidence (file:line, test ID or command output) | Note |

Specifically verify, by reading the code and not only the docs:

1. Every route in `source/config/urls.py` goes through `@protected(...)`, or is intentionally public (login, health, factor_login). List every exception.
2. Every view that reads academic data uses a `policy.*` scoped queryset, so no unscoped `Student`, `Enrollment` or `Grade` query reaches a response.
3. No raw SQL built with string formatting from request data exists in `source/`. Search for `cursor.execute`, `.raw(`, `extra(` and f-strings near SQL.
4. No template uses `|safe`, `mark_safe` or `autoescape off` on user data. Every `format_html` call passes user data as arguments, never inside the format string.
5. Every required audit event type from the assignment is emitted somewhere, and the audit model has the required fields.
6. `database/permissions.sql` gives `urs_app` no UPDATE or DELETE on `urs_audit`.
7. The test category minimums and the presence of T01–T20 (literal), with the IDs listed.
8. Report page count and sections (run `python scripts/build_report.py --check` and record the real output).
9. Submission preflight (run `python scripts/build_submission.py --preflight-only` and record the real output).
10. Git authorship: list the commit counts per author and flag it if one person authored everything (the assignment says contributions may be verified via repository history).

Finish with an **Open items** list ordered by grading impact, each marked as Codex-fixable or human-only.

## Acceptance criteria

- Every checklist item has a verdict backed by concrete evidence.
- No file other than `docs/plan/review-report.md` was modified (`git status` proves it).
