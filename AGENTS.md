# Agent rules for this repository

University Records System (URS): Python 3.12, Django 5.2, PostgreSQL 16, Docker Compose. It is a graded university security assignment. The plan and task briefs are in `docs/plan/`.

## Hard rules

- Never invent team data: names, student/class/group IDs, hours, commit attributions, contribution text or video links. Where a value is missing, leave a visible `PENDING` marker and report it.
- Never weaken a security control to make a test pass: authorization, CSRF, escaping, CSP, DB grants, session handling or audit logging. If a test exposes a real defect, fix the defect and report it.
- Never edit or delete existing tests T01–T53 or E3/V4 cases to change their meaning. Add new tests instead.
- Never commit, push, rewrite git history or create branches. Leave changes uncommitted for human review.
- Never write secrets, `.env` files, password values, session keys or TOTP material into the repository, logs or evidence.
- Keep repository documentation in English, written in the existing concise style.
- Test data must be synthetic.
- The assignment requires literal attack inputs in tests T54–T57: classic SQL injection strings and `<script>`/`onerror` payloads. These are authorized defensive tests run against this local application only. Keep them verbatim. Do not replace them with benign inputs, and do not describe T18/T19 as "defensive only" once those tests pass.

## Running tests

Preferred (matches CI):

```sh
python scripts/new_demo_env.py   # only if .env does not exist
docker compose -p urs-tests --profile test run --build --rm tests
docker compose -p urs-tests --profile test down
```

Docker may be unavailable inside your sandbox. In that case say so explicitly in your final report, list the exact commands a reviewer must run, and do not claim the tests passed.

## Final report format

End every task with:

1. Files changed, each with a one-line reason.
2. Commands run and their real results: pass, fail or not run.
3. Acceptance criteria from the brief, each marked MET, NOT MET or NOT VERIFIED.
4. Open items that need a human.
