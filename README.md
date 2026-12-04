# University Records System

This Information Security group project implements a university records portal with role-scoped access and a PostgreSQL audit trail. The demo contains synthetic records only. Django 5.2, Python 3.12 and PostgreSQL 16 were selected provisionally. Instructor approval for this stack is pending.

## Run the demo

Install Docker with Compose v2 and Python 3.12. Generate four independent local secrets with the provided command. To supply your own values, copy `.env.example` to `.env`. The runtime database password must have at least 16 characters, and the synthetic demo password must satisfy Django's validators.

```powershell
python scripts/new_demo_env.py
docker compose up --build --wait web
docker compose logs setup
```

Compose starts PostgreSQL, runs the trusted setup job, and starts the web process after setup succeeds. Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The demo binds to loopback and uses local HTTP. The Django development server is intended for this local demonstration.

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

### Run the tests

```sh
docker compose --profile test run --build --rm tests
```

Run the separate browser acceptance flow in a disposable Compose project. It creates a synthetic account, profile, enrollment and grade, then exercises that record through all five roles and uses audit events to confirm the changes.

```sh
python scripts/new_demo_env.py .env.qa --port 8001
docker compose -p urs-qa --env-file .env.qa --profile test run --build --rm smoke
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

For an empty setup without synthetic data, omit `--demo` and set `URS_BOOTSTRAP_USER` and `URS_BOOTSTRAP_PASSWORD`. Keep owner credentials out of the web process. For setup failures, read `docker compose logs db setup` and verify that `.env` values match the initialized database. Container configuration and Windows native validation are documented in the evidence index.

Use the trusted setup account to maintain course and teaching assignments. The lecturer must already have an enabled Lecturer membership.

```sh
docker compose run --rm setup python source/manage.py manage_catalog course SE305 "Secure Engineering"
docker compose run --rm setup python source/manage.py manage_catalog assign SE305 lecturer01
docker compose run --rm setup python source/manage.py manage_catalog unassign SE305 lecturer01
```

An operator can remove expired login quota rows and sessions with `docker compose run --rm setup python source/manage.py prune_auth_state`. In a persistent environment, schedule that maintenance under the trusted setup identity.

## Submission map

| Item | Location |
|---|---|
| Security report and editable source | [Report](report.pdf), [source](docs/report.md) |
| Design, controls and traceability | [Architecture](docs/architecture.md), [threat model](docs/threat-model.md), [matrix](docs/access-control-matrix.md), [policy](docs/access-control-policy.md), [traceability](docs/traceability.md) |
| Implementation and SQL | [Django source](source/), [database folder](database/) |
| Tests and evidence | [Results](docs/test-results.md), [test suite](tests/), [evidence index](evidence/evidence-index.md) |
| Security review and demo | [Remaining risks](docs/security-review.md), [demo script](docs/demo-script.md), [video link status](demo-video-link.txt) |
| Team materials | [Contribution statement template](contribution/statement-template.md), [open decisions](docs/decisions.md) |

The assessment archive or repository name, instructor approval, individual contribution PDFs and actual video depend on the team. The published development repository uses the name requested by the user.

To regenerate the report from its editable source, run `python scripts/build_report.py` with Pillow and ReportLab available. Rebuild the per-case result sheet with `python scripts/summarize_tests.py` after capturing fresh JUnit output at the documented path.
