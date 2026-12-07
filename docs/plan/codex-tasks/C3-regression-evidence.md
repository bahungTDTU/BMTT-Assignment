# Task C3: Full regression and final evidence capture

Read `AGENTS.md` first. This task depends on C1+C2: `tests/test_assignment_literal.py` must exist and pass.

## Work

1. Create `.env` with `python scripts/new_demo_env.py` if it does not exist. Never print or copy its values.
2. Run the full suite in Docker with JUnit output, saving the results under `evidence/final/<YYYY-MM-DD>/`:
   - `compose-pytest.txt` holds the console output.
   - `junit.xml` holds the JUnit report. Mount or copy it out of the container. One option is to add `--junitxml=/tmp/junit.xml` and `docker cp` it out. Another is a bind-mounted output folder. Do not change `compose.yaml` semantics for the normal demo.
3. Run the browser tests for T56 with `URS_BROWSER_EVIDENCE_DIR` pointing inside the evidence folder, so `T56-*.png` screenshots are captured.
4. Start the demo (`python scripts/run_demo.py start --project urs-final --env-file .env`), run the smoke flow (`docker compose -p urs-final --profile test run --build --rm --no-deps smoke`), save the output as `smoke.txt`, then stop the demo.
5. Copy the new JUnit file to `evidence/test-results/junit.xml` only if `scripts/summarize_tests.py` needs it to regenerate `docs/test-results.md`. Record in `README.md` of the evidence folder what each file is and which command produced it.
6. Write `evidence/final/<date>/verification.md` with the totals (collected, passed, failed, skipped), the environment (Docker, PostgreSQL and Python versions), the date, and the git commit or working-tree state.

## Acceptance criteria

- The real totals are recorded, and they show 0 failed and 0 skipped. If anything fails, stop, report it and do not rewrite the evidence to hide it.
- The evidence contains no passwords, session keys, `.env` contents or full password hashes.
- The T56 screenshots exist.

## Verification

```sh
git status --short evidence/
grep -iE "password=|sessionid|URS_.*PASSWORD" -r evidence/final || echo "clean"
```
