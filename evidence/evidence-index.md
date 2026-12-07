# Verification evidence

## Final assignment verification · 2026-12-05

T18 and T19 are verified with literal inputs in the final Compose/Chromium run. [Final verification](final/2026-12-05/verification.md) · [Assignment traceability](../docs/traceability.md#mandatory-test-comparison)

| Run or scenario | Recorded outcome | Evidence |
|---|---|---|
| Full suite, final run | 158 collected, 158 passed, 0 failed, 0 skipped | [Console](final/2026-12-05/compose-pytest.txt) · [JUnit](final/2026-12-05/junit.xml) |
| Full suite, first run | 157 passed and 1 failed when T44 crossed the fixed login quota window | [Console](final/2026-12-05/compose-pytest-run1-T44-window-flake.txt) |
| T18, T54–T55 | Passed. Login was rejected generically and role-scoped searches returned no matches. | [Final verification](final/2026-12-05/verification.md) · [JUnit](final/2026-12-05/junit.xml) |
| T19, T56–T57 | Passed. Stored input rendered as text in Chromium and server HTML encoded it. | [Final verification](final/2026-12-05/verification.md) · [Screenshots](final/2026-12-05/screenshots/) |
| Demo launch and five-role smoke | Database and web services were healthy and the browser smoke passed. | [Launch](final/2026-12-05/demo-start.txt) · [Smoke](final/2026-12-05/smoke.txt) |

## Historical baseline artifacts

See also the [V4 verification evidence](enterprise/README.md#v4-00-to-v4-10) and [V4 qualification](enterprise/2026-12-05-v4-09/verification.md).

Validation used synthetic data. Native tests ran on Windows with Python 3.12.16, Django 5.2.20, PostgreSQL 16.14 and Microsoft Edge. The Docker Compose demo used PostgreSQL 16.16. The browser acceptance run used the normal web process with the `urs_app` identity. Pytest uses a separate PostgreSQL database and opens dedicated runtime connections for privilege checks.

| Artifact | Requirement or test | Method |
|---|---|---|
| [Native pytest console](test-results/pytest.txt), [JUnit XML](test-results/junit.xml) | T01–T53 | `python -m pytest -v --tb=short --junitxml=evidence/test-results/junit.xml` |
| [Compose pytest console](test-results/compose-tests.txt) | T01–T53 | `docker compose --profile test run --rm -T tests` against the separate Linux test database |
| [Compose browser acceptance](test-results/compose-smoke.txt), [Edge browser acceptance](test-results/browser-edge.txt), [account status audit](screenshots/release-auditor-account-status.png) | Five roles, lifecycle, withdrawal, responsive sign-in | `docker compose --profile test run --rm -T smoke` and an independent Edge run against the web container |
| [Upgrade compatibility](test-results/upgrade-compatibility.txt) | Migration and existing data preservation | Seed previous GitHub commit `d78f351` in a fresh database, apply current migration, compare synthetic rows and scores, repeat setup |
| [Test results screenshot](screenshots/test-suite-results.png) | Task 4 submission evidence | Browser capture of actual pytest console excerpts with the full output linked above |
| [Accounts and roles](screenshots/accounts-and-roles.png) | Account setup and T16 | Browser login as synthetic Administrator and open account list |
| [Before grade change](screenshots/T10-lecturer-grade-before.png), [allowed grade change](screenshots/T10-lecturer-grade-updated.png) | T10 | Browser login as assigned lecturer, submit 9.30, observe the updated roster |
| [Denied grade-register access](screenshots/T17-administrator-denied.png) | T17 | Browser requests the grade-register view with the Administrator role, observes HTTP 403 |
| [Successful and denied events](screenshots/audit-success-and-denial.png) | T10, T14, T17, T20 | Browser reads persisted events as Security Auditor |
| [Literal stored text](screenshots/T19-literal-markup.png) | T19 defensive variant | Playwright stores and reloads harmless HTML-shaped text through the contact form |
| [Hash screenshot](screenshots/T05-password-hashes-redacted.png), [query output](test-results/password-hashes-redacted.txt) | T05 | Browser capture of an actual PostgreSQL query after masking the entire digest |
| [Runtime grants](test-results/runtime-grants.txt) | T22, T33, T52 | Query privilege metadata from the web container's authenticated `urs_app` connection |

A fresh isolated Compose project passed configuration validation and launched a healthy web service after the trusted migration job completed. The browser created a synthetic Student account, profile and enrollment, saved a lecturer grade, confirmed it as Registrar and Student, withdrew the enrollment and confirmed the retained grade. It exercised password rotation, disable/re-enable, active-role switching and read-only audit filters for the new records. The Linux browser image needed the explicit `libatomic1` dependency before Playwright could install.

The baseline artifacts cover the original variants in the [test plan](../docs/test-plan.md). No session token, credential or digest is included in the baseline artifacts.
