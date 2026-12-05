# University Records System

URS Enterprise 4.0 is a university records portal with five role-based workspaces and a PostgreSQL audit trail. The local demo uses synthetic records and runs Python 3.12, Django 5.2 and PostgreSQL 16. [Screenshot atlas](docs/upgrade/v4/screenshot-atlas.md) · [Release notes and scope](docs/upgrade/v4/release-notes.md)

## Run the demo

Install Docker with Compose v2 and Python 3.12. Generate independent local secrets with the provided command. To supply your own values, copy `.env.example` to `.env`. The runtime database password must have at least 16 characters, and the synthetic demo password must satisfy Django's validators.

```powershell
python scripts/new_demo_env.py
python scripts/run_demo.py start
```

Generate `.env` once, then reuse it. The launcher starts PostgreSQL, runs the trusted setup job, and starts the web process after setup succeeds. Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The demo binds to loopback and uses local HTTP. The Django development server is intended for this local demonstration.

### Docker container count

| Use | Services |
|---|---|
| Demo running | `db` and `web` |
| HTTPS staging running | `db`, `web` and `proxy` |
| Startup | `setup` runs migrations and grants once, then exits |
| Verification | `db-test` is the test database, `tests` runs pytest and `smoke` runs Chromium |

Docker Desktop groups the demo's `db` and `web` under one Compose project. PostgreSQL keeps its own volume and the web service connects with its restricted database account. The launcher removes the one-time `setup` container after it runs. A fresh demo project shows only `db` and `web`. Exited containers from earlier Compose runs can still appear in Docker Desktop.

```powershell
python scripts/run_demo.py status
python scripts/run_demo.py stop
```

Stopping the demo keeps its volume. Use the same project name and environment file when restarting. Pass `--project` and `--env-file` on each launcher command if you chose a separate project or configuration. Setup output appears directly in the launcher. The standard `docker compose up --build --wait web` command also works and leaves a completed setup container whose logs can be inspected later.

| Role | Synthetic username |
|---|---|
| Student | `student01`, `student02` |
| Lecturer | `lecturer01`, `lecturer02` |
| Registrar | `registrar01` |
| Security Auditor | `auditor01` |
| System Administrator | `admin01` |
| Multiple roles | `dual01` holds Lecturer and System Administrator |
| Disabled account | `disabled01` |

Enabled demo accounts initially use the password you set in `URS_DEMO_PASSWORD`. The setup job seeds a fresh database once. Subsequent runs apply migrations and grants and preserve changes to existing accounts and records.

Users can change their own passwords from the account navigation. Administrators can disable and re-enable other accounts. Disabling an account invalidates earlier sessions even if it is later re-enabled. Registrar and administrator lists and lecturer rosters have searchable tables.

Students can download their own transcript CSV, and lecturers can download an assigned roster CSV. Registrars can preview and confirm a bounded batch of new enrollments from the Enrollments workspace. [CSV format, limits and scope](docs/upgrade/adr/0005-data-exchange.md)

Start with the [five-role walkthrough](docs/upgrade/v4/handoff.md#reviewer-walkthrough). If setup fails, check the launcher output for the generated environment file, local port and password validation. Reuse the same project name and environment file to retain the demo volume.

### Run the tests

```sh
docker compose -p urs-tests --profile test run --build --rm tests
docker compose -p urs-tests --profile test down
```

Run the separate browser acceptance flow in a disposable Compose project. It creates a synthetic account, profile, enrollment and grade, then exercises that record through all five roles and uses audit events to confirm the changes.

```sh
python scripts/new_demo_env.py .env.qa --port 8001
python scripts/run_demo.py start --project urs-qa --env-file .env.qa
docker compose -p urs-qa --env-file .env.qa --profile test run --build --rm --no-deps smoke
python scripts/run_demo.py stop --project urs-qa --env-file .env.qa
```

The [GitHub verification workflow](.github/workflows/verification.yml) runs both suites. The browser acceptance flow uses the normal web service and its runtime database privileges.

The test service uses a separate temporary PostgreSQL service. Pytest creates and deletes the Django test database there. To use local Python 3.12 and PostgreSQL 16 instead, install `tests/requirements.txt` in a virtual environment and install Chromium with `python -m playwright install chromium`. Set `URS_DB_NAME=urs_test_control`, supply credentials for the trusted `urs_owner` role on an isolated PostgreSQL cluster, set `URS_APP_PASSWORD`, `URS_SECRET_KEY`, and `URS_LOCAL_HTTP=1`, then run `python -m pytest -v` from the repository root. The DB checks expect the test database name to start with `test_urs_test_control`. Microsoft Edge can be selected with `URS_BROWSER_CHANNEL=msedge`.

### Native PostgreSQL setup

On an isolated PostgreSQL 16 cluster, create the `urs` database owned by the trusted bootstrap identity `urs_owner`. That identity needs permission to provision `urs_app`. Install `source/requirements.txt` and use the following commands from the repository root after configuring the variables below.

```sh
# Trusted setup process with URS_DB_USER=urs_owner and its own database password.
python source/manage.py setup_urs --demo
# Separate web process with URS_DB_USER=urs_app and its own database password.
python source/manage.py runserver 127.0.0.1:8000 --noreload
```

| Variable | Purpose |
|---|---|
| `URS_SECRET_KEY` | Private Django signing secret for both setup and web |
| `URS_DB_HOST`, `URS_DB_PORT`, `URS_DB_NAME` | Database connection. Defaults are `127.0.0.1`, `5432`, and `urs` |
| `URS_DB_USER`, `URS_DB_PASSWORD` | Current process's database identity and password |
| `URS_APP_PASSWORD`, `URS_DEMO_PASSWORD` | Runtime identity and synthetic demo passwords, read by setup |
| `URS_LOCAL_HTTP=1` | Permits non-Secure cookies for the loopback demo |
| `URS_ALLOWED_HOSTS` | Comma-separated approved hostnames. Defaults to `127.0.0.1,localhost` |

For an empty setup without synthetic data, omit `--demo` and set `URS_BOOTSTRAP_USER` and `URS_BOOTSTRAP_PASSWORD`. Keep owner credentials out of the web process. For a demo launch failure, review the setup output and `docker compose logs db`, and verify that `.env` values match the initialized database. Container configuration and Windows native validation are documented in the evidence index.

Use the trusted setup account to maintain the catalog, terms, offerings and teaching assignments. The lecturer must already have an enabled Lecturer membership.

```sh
docker compose run --rm setup python source/manage.py manage_catalog catalog SE305 "Secure Engineering"
docker compose run --rm setup python source/manage.py manage_catalog term F26 "Fall 2026" 2026-09-01 2026-12-30
docker compose run --rm setup python source/manage.py manage_catalog term-phase F26 ACTIVE
docker compose run --rm setup python source/manage.py manage_catalog offering SE305-F26-01 SE305 F26 01
docker compose run --rm setup python source/manage.py manage_catalog assign SE305-F26-01 lecturer01
```

The existing `course` command maintains undated courses in the legacy term. Use `unassign <offering> <username>` to remove a teaching assignment and `term-phase <term> CLOSED` to record term closure. The Student workspace links to a print-friendly transcript. A grade edit always uses the revision loaded with the form, and withdrawal retains existing marks in the transcript.

The **Sessions** page lists your other sign-ins and lets you revoke a single session or all other sessions. Open **Account security** from that page to set up an authenticator app and save one-time recovery codes. A recent sign-in or explicit identity verification is required for sensitive changes. For existing environments without an MFA key, see the [key configuration and recovery ADR](docs/upgrade/adr/0003-factor-and-session-assurance.md). To recover an enabled account's password, a trusted operator can use the hidden prompt in an interactive terminal.

```sh
docker compose run --rm setup python source/manage.py recover_account student01
```

Successful recovery revokes all existing sessions for the account. The Security Auditor can filter audit history by UTC date range, event, result, actor ID or request ID and open a metadata-only event detail. The Security activity page links aggregate results to authorized history. Trusted operators can verify independently signed checkpoints. [Checkpoint operation](docs/upgrade/adr/0004-audit-checkpoints.md)

Download a Student's own transcript or a Lecturer's assigned roster using the current on-screen filters. Registrars can upload a bounded enrollment CSV, inspect their private preview and confirm new enrollments after recent verification. [Data exchange scope](docs/upgrade/adr/0005-data-exchange.md)

An operator can remove expired login quota rows and sessions with `docker compose run --rm setup python source/manage.py prune_auth_state`. In a persistent environment, schedule that maintenance under the trusted setup identity.

### Local staging with HTTPS

Use the separate [operations runbook](docs/upgrade/operations-runbook.md) for Gunicorn, loopback Nginx TLS, the staging health checks and an isolated PostgreSQL backup and restore drill. The default Compose file continues to serve the local assignment demo over HTTP.

## Submission map

| Item | Location |
|---|---|
| Security report and editable source | [Report](report.pdf), [source](docs/report.md) |
| Design, controls and traceability | [Architecture](docs/architecture.md), [threat model](docs/threat-model.md), [matrix](docs/access-control-matrix.md), [policy](docs/access-control-policy.md), [traceability](docs/traceability.md) |
| Implementation and SQL | [Django source](source/), [database folder](database/) |
| Tests and evidence | [Results](docs/test-results.md), [test suite](tests/), [evidence index](evidence/evidence-index.md) |
| Final assignment verification | 158 collected, 158 passed, 0 failed, 0 skipped in Compose/Chromium. T54–T55 verified T18 and T56–T57 verified T19 with literal inputs. [Final verification](evidence/final/2026-12-05/verification.md) · [JUnit](evidence/final/2026-12-05/junit.xml) · [Browser screenshots](evidence/final/2026-12-05/screenshots/) |
| Security review and demo | [Remaining risks](docs/security-review.md), [demo script](docs/demo-script.md), [video link status](demo-video-link.txt) |
| Team materials | [Contribution statement template](contribution/statement-template.md), [open decisions](docs/decisions.md) |
| Local review and release | [V4 handoff](docs/upgrade/v4/handoff.md), [system design](docs/upgrade/system-design.md), [V4 release gates](docs/upgrade/v4/release-gates.md), [enterprise evidence](evidence/enterprise/README.md) |

For the local enterprise upgrade, see [stage progress and test results](docs/upgrade/progress.md).

Build the neutral review ZIP with `python scripts/build_submission_review.py --archive-root URS_V4_REVIEW --output output/URS_V4_REVIEW.zip`. Compare the ZIP's SHA-256 with its release receipt and use the [runtime manifest](evidence/enterprise/2026-12-05-v4-09/runtime-sha256.json) to compare executable inputs. The [progress ledger](docs/upgrade/progress.md#v4-github-verification--2026-12-05) records the hosted V4 result. The official submission name, three individual contribution PDFs and verified video remain team inputs.

To regenerate the report from its editable source, run `python scripts/build_report.py` with Pillow and ReportLab available.

For the official submission, copy `submission/team.example.json` to `submission/team.json` and complete the team data, three member statements and `demo-video-link.txt`. From the repository root in Windows PowerShell, run:

```powershell
.venv\Scripts\python.exe scripts/build_report.py --check
.venv\Scripts\python.exe scripts/build_contributions.py
.venv\Scripts\python.exe scripts/build_submission.py --preflight-only
.venv\Scripts\python.exe scripts/build_submission.py
```

The last command creates `output/<name>.zip` and `output/<name>.sha256`. The default name comes from the team file. Use `--name ClassID_GroupID_StudentID` to supply a different name in the required format. Preflight reports a dirty working tree as a warning.
