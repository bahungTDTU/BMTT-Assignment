# Final assignment verification · 2026-12-05

Base commit `cecd63b` plus the uncommitted working tree on branch `codex/finalize-submission`, which adds `tests/test_assignment_literal.py` (T54–T57). Synthetic data only.

## Environment

Docker Engine 29.8.0 (Docker Desktop, Windows host). Test image: Python 3.12.16, pytest 9.2.0, Django 5.2.20 and Playwright Chromium. Temporary PostgreSQL 16 service `db-test`.

## Results

| Run | Command | Result |
|---|---|---|
| Full suite (final) | `docker compose -p urs-tests --profile test run tests python -m pytest -v --junitxml=/tmp/junit.xml` with `URS_BROWSER_EVIDENCE_DIR=/tmp/shots` | **158 collected, 158 passed, 0 failed, 0 skipped** · [console](compose-pytest.txt) · [JUnit](junit.xml) |
| Full suite (first attempt) | Same command | 157 passed, 1 failed: T44. See the note below · [console](compose-pytest-run1-T44-window-flake.txt) |
| Demo launch | `python scripts/run_demo.py start --project urs-final --env-file .env` | `db` and `web` healthy · [output](demo-start.txt) |
| Five-role browser smoke | `docker compose -p urs-final --env-file .env --profile test run --build --rm --no-deps smoke` | Passed · [output](smoke.txt) |

## Literal mandatory scenarios

| Assignment test | Executed cases | Input | Outcome |
|---|---|---|---|
| T18: SQL injection in login or search | T54 (login), T55 (Registrar, Lecturer and Administrator search) | `' OR '1'='1' --`, `admin01'--`, `' OR 1=1;--`, `x'; DROP TABLE urs_user; --`, `' OR '1'='1` as password; search terms `' OR '1'='1`, `%' --`, `') OR 1=1 --` | Generic HTTP 400 on login with no session, no DB error text, no data change, `urs_user` intact and failures audited. Searches return HTTP 200 with no rows and stay in role scope. |
| T19: script stored and displayed | T56 (Chromium), T57 (server HTML) | `<script>alert('T19')</script>`, `<img src=x onerror=alert('T19')>`, `"><svg onload=alert('T19')>` stored in Student address and Registrar full name | Text renders literally on the profile, the Registrar list and record, and the Lecturer roster. No dialog fired, no element was created from the input, CSP header present and HTML encoded. [Screenshots](screenshots/) |

## Note on T44

The first run failed T44 (`test_lifecycle.py`) with HTTP 400 where 429 was expected. The test counts attempts in the fixed five-minute quota window. The captured log shows the first account reaching 429 as expected, and the second account's counter restarting because the run crossed a window boundary. The test does not freeze the clock. The application change under review does not touch the login throttle. The immediate rerun passed 158/158. Freezing the clock in T44, as T45 already does, is recommended.

The failing log had the per-run random synthetic fixture password redacted. No `.env` values, session keys or password hashes appear in this folder.

## Post-review rerun

After the C9 compliance review, the Registrar enrollment-create form was changed to draw its Student choices from `policy.students`. Two stale threat-model descriptions were also corrected. The full suite was rerun with the same Compose command and recorded **158 passed, 0 failed, 0 skipped**. The console and JUnit files above come from the run before this one-line scoping change.
