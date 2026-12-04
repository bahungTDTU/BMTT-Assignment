# Verification evidence

This table preserves the original baseline artifacts. For the current local review, use [U7 clean archive verification](enterprise/README.md#u7), [U6 performance and accessibility](enterprise/README.md#u6), and the [assignment comparison](../docs/traceability.md). The original console, screenshots and result sheet remain available below.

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

The [test plan](../docs/test-plan.md) defines the scope of T04, T18, T19, T22 and T33. Only the described variants were executed. No session token, credential or digest is included in the artifacts.
