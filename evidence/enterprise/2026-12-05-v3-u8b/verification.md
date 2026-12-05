# U8B local verification

Date 2026-12-05. The working branch remains `upgrade/urs-enterprise` at entry HEAD `51253ae` with local R1 through U8B changes. These runs use synthetic PostgreSQL 16 with the U8A schema and grants. U8B makes no schema or grant changes.

| Check | Actual outcome |
|---|---|
| Windows Python/Edge `python -m pytest -v --tb=line --junitxml=.local/v3-u8b-native.xml` | Exit 0, 114 passed in 57.47 s with no failures or skips. |
| Docker/Chromium via `docker compose run --rm -T tests`, using read-only source, tests and database mounts | Exit 0, 114 passed in 33.49 s with no failures or skips. |
| Checkpoint negative cases in disposable PostgreSQL | The operator check distinguished changed, removed and new rows. A late commit whose sequence ID fell below the highest covered ID remained uncheckpointed. Wrong key, changed signature, stale receipt and noncanonical entry order were rejected. |
| Real staging backup/restore from `urs-stage-u8a-restored` to `urs-stage-u8b-verified` | The source checkpoint covered nine rows. After restoring the 79,618-byte archive to a separate database, verification with only the trusted public key and expected receipt returned intact 9, changed 0, missing 0 and uncheckpointed 0. The private signing key and receipt were kept outside the database archive. |
| Auditor sign-in and activity page | Four other roles received 403. The report showed fixed metadata counts and opened the existing filtered Audit history. The 375-pixel browser test checked keyboard focus, daily table availability, page reflow and a working filtered link. The per-request view excluded unrelated events. |

[Checkpoint operator instructions and trust limits](../../../docs/upgrade/adr/0004-audit-checkpoints.md) · [Test source](../../../tests/test_v3_audit.py). Runner output and test key files remain under `.local`. No signing key, staged archive, or raw session capture is included in shared evidence.
