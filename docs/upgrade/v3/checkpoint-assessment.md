# URS V3 checkpoint

Local review date 2026-12-05. Continuation starts from `51253aee2dce9507e87984efae9c2031da6134b0` on `upgrade/urs-enterprise`. At entry the remote upgrade branch matched HEAD, remote `main` was `67a9d24`, and `git merge-base --is-ancestor 352a4dc8b71303263a8a98868408dadb611068e1 HEAD` succeeded. The only untracked file was the user's `PROJECT_STATUS.md`, which describes the earlier baseline and was preserved. The checkpoint reported in the V3 prompt was reconciled with the active ledger. No separate `progress*.md` attachment was found next to the prompts.

| Scope | Status at the checkpoint | Evidence |
|---|---|---|
| Current source, original cases and fresh regression | VERIFIED_LOCAL | Python 3.12 on Windows with Edge and a disposable PostgreSQL 16 database on loopback. `python -m pytest --collect-only -q` collected 89 tests and confirmed every ID T01–T53. `python -m pytest -v --tb=line` passed 89/89 on Windows and 89/89 on Docker/Chromium, zero failures or skips. |
| Two-service demo and database configuration | VERIFIED_LOCAL | `python scripts/run_demo.py start --project urs-v3-r0 --env-file .local/v3-r0-demo.env` and `docker compose ps --all` showed exactly `db` and `web`, both healthy before test services were started. `manage.py check` found zero issues, migration drift reported no changes and `showmigrations urs` listed all five migrations applied. The five-role Chromium smoke passed. |
| Effective runtime privileges | VERIFIED_LOCAL | The real `web` connection used `urs_app`. It lacked database CREATE/TEMP. `urs_audit` and `urs_graderevision` allowed SELECT/INSERT and denied UPDATE, DELETE and TRUNCATE. |
| Hosted staging and Compose | VERIFIED_CI | Both jobs completed successfully on exact entry commit `51253ae`. [GitHub Actions](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47484407795) |
| Prior local acceptance | Historical evidence | U5 recovery and image review, U6 workload and accessibility, and U7 extracted archive verification keep their original environment and source scope. [Progress ledger](../progress.md) |
| Exact T04, T18 and T19 at the checkpoint | Partial | T04 checked server-row deletion without presenting the former identifier. T18 used literal quoted input. T19 used inert markup. The original assignment's page 5 defines the mandatory scenarios. [Traceability](../../traceability.md#mandatory-test-comparison) |
| Technology approval | Confirmed for this continuation | The project owner confirmed the existing stack for this project. This records their instruction as the working approval assumption. |
| Official submission | BLOCKED | Official identifiers, actual individual contributions and the team's verified video remain outstanding. [Checklist](../release-checklist.md) |

The run used disposable synthetic projects `urs-v3-r0` and `urs-v3-native-db`. Full runner output, the test inventory and Django checks are in ignored `.local/v3-r0-*` files. Evidence for later changes must identify its own tested files and results.

## Final assignment closure · 2026-12-05

The final assignment run closes the literal T18/T19 gaps recorded at the V3 checkpoint. T04 was verified in R1, and T54–T55 and T56–T57 passed for T18 and T19 respectively. The final Compose/Chromium suite recorded 158 collected, 158 passed, 0 failed, 0 skipped. [Final verification](../../../evidence/final/2026-12-05/verification.md)
