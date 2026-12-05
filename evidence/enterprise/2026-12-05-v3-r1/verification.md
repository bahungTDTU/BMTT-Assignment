# V3 R1 local verification

Run date 2026-12-05. Tests used synthetic data and PostgreSQL 16. The source was entry commit `51253aee2dce9507e87984efae9c2031da6134b0` plus [test_v3_assignment.py](../../../tests/test_v3_assignment.py), SHA-256 `e0a81b0ac5e8b8292436d6a4a4cb4bd10cad55e879bb9ecaf47fa16ffde7d6d2`. Runtime source, migrations and grants were unchanged from entry. The new verification is local. [Entry checkpoint](../../../docs/upgrade/v3/checkpoint-assessment.md)

| ID | Preconditions and action | Actual outcome | Result |
|---|---|---|---|
| E3-ASG-04 / T04 | A synthetic Student authenticated and accessed their profile. After CSRF-valid logout a separate client carried the already invalidated identifier to the same protected GET and a CSRF-valid contact POST. | Logout and both protected attempts returned 302 to sign-in. The attempted read and write were unauthenticated. The server session row stayed absent, the profile stayed unchanged and the audit log had one logout and no contact update. Fresh login restored normal access without reviving the old session. | PASS, exact scenario |
| E3-ASG-18 / T18 | An anonymous synthetic client submitted a benign quoted username through the login form against PostgreSQL, followed by a known-valid login. | The driver call received the value as a separate bound parameter. The browser response was generic HTTP 400 with no rendered SQL or traceback. There was no new session or change in account count. The controlled anonymous failure reason was logged and valid login succeeded. | PASS for binding and denial, partial assignment match |
| E3-ASG-19 / T19 | A synthetic Student saved an ordinary address and then inert markup-shaped text. The browser reloaded the profile, reopened the contact form and checked the Registrar's edit form from a separate authenticated context. | The inert text persisted exactly. Raw HTML contained encoded text in the profile and both edit forms. Visible text and textarea values matched, and no element was created from the input. The original browser regression continues to check CSP. | PASS for inert text and encoding, partial assignment match |

The suite exercises neither literal injection input nor executable stored content. The T18 and T19 assignment outcomes remain unverified for those literal inputs. No session value, credential, query dump or browser trace is included in the evidence.

| Verification command | Result |
|---|---|
| Windows `.venv/Scripts/python.exe -m pytest tests/test_v3_assignment.py -v --tb=line` | Exit 0, 3 passed with Microsoft Edge. |
| Windows `.venv/Scripts/python.exe -m pytest --collect-only -q` | Exit 0, 92 collected. |
| Windows `.venv/Scripts/python.exe -m pytest -v --tb=line --junitxml=.local/v3-r1-native.xml` | Exit 0, 92 passed in 23.36 s, zero failed or skipped. [Sanitized JUnit](native-junit.xml) removes only the host name. |
| `docker compose -p urs-v3-r0 --env-file .local/v3-r0-demo.env --profile test run --build --rm -T tests python -m pytest tests/test_v3_assignment.py -v --tb=line -o cache_dir=/tmp/urs-pytest-cache` | Exit 0, 3 passed on Chromium. |
| `docker compose -p urs-v3-r0 --env-file .local/v3-r0-demo.env --profile test run --rm -T tests` | Exit 0, 92 passed in 18.43 s, zero failed or skipped. |
| `docker compose -p urs-v3-r0 --env-file .local/v3-r0-demo.env --profile test run --rm --no-deps -T smoke` | Exit 0, five roles and mobile sign-in passed against the synthetic demo. |
| `python scripts/run_demo.py start --project urs-v3-r1-smoke --env-file .local/v3-r1-smoke.env` and `docker compose -p urs-v3-r1-smoke --env-file .local/v3-r1-smoke.env --profile test run --build --rm --no-deps -T smoke` | Exit 0 for startup and fresh smoke. The new project showed only healthy `db` and `web` before the browser run. All five roles and mobile sign-in passed from the new database volume. |

The first R1 test run failed in E3-ASG-19 on Windows and Compose because its test called the synchronous Django ORM while Playwright's event loop was active. The persistence assertion was moved outside the Playwright context. Both focused suites and both full suites passed after the correction. Full first and final runner logs remain under ignored `.local/v3-r1-*` files.

References used for defensive checks: [Django 5.2 sessions](https://docs.djangoproject.com/en/5.2/topics/http/sessions/), [database instrumentation](https://docs.djangoproject.com/en/5.2/topics/db/instrumentation/) and [security guidance](https://docs.djangoproject.com/en/5.2/topics/security/).
