# Verification evidence

Validation used synthetic data on Windows with Python 3.12.16, Django 5.2.20, PostgreSQL 16.14 and Microsoft Edge. The web demo used `urs_app`. Pytest used a disposable PostgreSQL database and opened dedicated `urs_app` connections for privilege checks.

| Artifact | Requirement or test | Method |
|---|---|---|
| [Pytest console](test-results/pytest.txt), [JUnit XML](test-results/junit.xml) | T01–T43 | `python -m pytest -v --tb=short --junitxml=evidence/test-results/junit.xml` |
| [Test results screenshot](screenshots/test-suite-results.png) | Task 4 submission evidence | Browser capture of actual pytest console excerpts with the full output linked above |
| [Accounts and roles](screenshots/accounts-and-roles.png) | Account setup and T16 | Browser login as synthetic Administrator and open account list |
| [Before grade change](screenshots/T10-lecturer-grade-before.png), [allowed grade change](screenshots/T10-lecturer-grade-updated.png) | T10 | Browser login as assigned lecturer, submit 9.30, observe the updated roster |
| [Denied grade-register access](screenshots/T17-administrator-denied.png) | T17 | Browser requests the grade-register view with the Administrator role, observes HTTP 403 |
| [Successful and denied events](screenshots/audit-success-and-denial.png) | T10, T14, T17, T20 | Browser reads persisted events as Security Auditor |
| [Literal stored text](screenshots/T19-literal-markup.png) | T19 defensive variant | Playwright stores and reloads harmless HTML-shaped text through the contact form |
| [Hash screenshot](screenshots/T05-password-hashes-redacted.png), [query output](test-results/password-hashes-redacted.txt) | T05 | Browser capture of actual local psql query output after masking the entire digest |
| [Runtime grants](test-results/runtime-grants.txt) | T22, T33 | Query PostgreSQL privilege metadata through an authenticated `urs_app` connection |

Native demo setup migrations and a second setup run completed on PostgreSQL 16.14. The initial test run exposed a disable form error and the native runtime start exposed a missing SELECT grant on Django's migration metadata. Both were corrected before collecting the published evidence. Setup and web processes were then run with distinct DB identities. `docker compose --profile test config --quiet` passed. Docker execution was unavailable on this host because the Linux engine named pipe was missing.

The [test plan](../docs/test-plan.md) defines the scope of T04, T18, T19, T22 and T33. Only the described variants were executed. No session token, credential or digest is included in the artifacts.
