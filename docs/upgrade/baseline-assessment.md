# U0 baseline assessment

## Repository and boundaries

The delivered assignment is commit `352a4dc8b71303263a8a98868408dadb611068e1`. The application uses Python 3.12, Django 5.2, PostgreSQL 16, server-rendered Django templates and local CSS. Docker Compose and the GitHub verification workflow run pytest and Playwright with separate synthetic databases. The instructor's stack approval remains pending.

| Area | Observed source and behavior |
|---|---|
| Entry points | [URL declarations](../../source/config/urls.py) and [route policy](../routes.md) cover authentication and role selection, own student records, lecturer courses and grade forms, registrar records and enrollments, audit/policy read views, and account lifecycle. |
| Identity | [Views](../../source/urs/views.py), [throttle](../../source/urs/login_throttle.py) and [request guards](../../source/urs/http.py) implement Argon2id sign-in, attempt windows, current account and role checks, password rotation and session epoch revocation. |
| Authorization | [Policy selectors](../../source/urs/policy.py) check active-role capability, profile ownership and teaching assignments before a view renders records, searches or performs writes. The [access matrix](../access-control-matrix.md) is the baseline contract. |
| Academic data | [Models](../../source/urs/models.py) maintain protected relationships and constrain grade values. Enrollment is unique for a student/course pair. Withdrawal retains the existing grade. |
| Database and audit | [Migrations](../../source/urs/migrations/) are canonical. The owner runs [setup](../../source/urs/management/commands/setup_urs.py), with [runtime grants](../../database/permissions.sql) applied separately. The normal web process uses `urs_app`. Audited writes share a transaction with their success event. |
| Privileged commands | Trusted setup, catalog/teaching assignments and authentication-state cleanup are outside web role permissions. See the [operating instructions](../../README.md#native-postgresql-setup). |
| Verification and submission | Original test IDs T01–T53, [published evidence](../../evidence/evidence-index.md), an editable report and [seven-page PDF](../../report.pdf) are present. Existing evidence is tied to the baseline. |

## Priority risks to address

| Priority | Baseline observation | Stage |
|---|---|---|
| Runtime identity | Setup creates a restricted role when absent. The existing-role path needs evidence that stale privileged attributes and inherited memberships are rejected. | U1 |
| Protected feedback | Generic errors, cache directives and fallback behavior need explicit regression coverage, including when session storage is unavailable. | U1 |
| Academic concurrency and history | The scope is a single course per enrollment. Future term or offering support needs an additive migration and a verified history model. Grade editing needs an explicit stale-write policy. | U3 |
| Runtime and recovery | Compose starts Django's development server. Production-like configuration and an isolated backup/restore drill are outstanding. | U5 |
| Residual identity risk | Password-based access and source-based login limits remain exposed to common account compromise and shared-source quota limitations. | U4/U8 |

## Verification commands

- Use `python -m pytest --collect-only -q` and the native environment variables in the README to confirm the case inventory and run pytest.
- Create an isolated secret file with `python scripts/new_demo_env.py .local/enterprise-u0.env --port 58763`.
- Run Compose with `-p urs-enterprise-u0 --env-file .local/enterprise-u0.env --profile test`, first `config --quiet`, then `run --build --rm -T tests` and `run --build --rm -T smoke`.
- Prior upgrade evidence compares synthetic records and scores from `d78f351`. Future migration work will record primary keys, relationships and business values before and after an isolated upgrade. See the [migration plan](migration-plan.md).
