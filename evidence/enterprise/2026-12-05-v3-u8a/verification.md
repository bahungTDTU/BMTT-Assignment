# U8A local verification

Date 2026-12-05. Tests used synthetic PostgreSQL 16 databases in Windows/Docker Desktop. Entry HEAD was `51253aee2dce9507e87984efae9c2031da6134b0` on `upgrade/urs-enterprise`. Results include the local U8A source, migration `0006_enterprise_identity`, runtime grants, and [identity tests](../../../tests/test_v3_identity.py).

| Check | Actual outcome |
|---|---|
| Windows Python 3.12/Edge `python -m pytest -v --tb=line --junitxml=.local/v3-u8a-native.xml` | Exit 0, 108 passed in 44.59 s, no failures or skips. |
| Docker Compose test service with source, tests and SQL bind-mounted read-only | Exit 0, 108 passed in 34.91 s on Chromium, no failures or skips. |
| Fresh `run_demo.py start`, migration check and ordinary browser smoke | Healthy `db` and `web`, no migration drift, and the five non-enrolled demo roles and mobile sign-in passed. |
| Upgrade from staging built from exact entry HEAD | A fresh synthetic source data volume was upgraded in place. All 12 pre-existing persistent data fingerprints excluding the migration ledger were unchanged. Migration 0006 applied and `manage.py check` reported no issues. |
| `scripts/check_identity_restore.py`, separate source and target staging volumes | Exit 0. A 79,185-byte archive was restored. All 15 fingerprints matched, including encrypted authenticator and hashed recovery metadata. The restored user signed in with their authenticator and with an unused recovery code. The spent code remained invalid. The probe used the source encryption key through private target configuration and a distinct target certificate. |
| Effective restored SQL privileges | `urs_app` lacks database CREATE/TEMP and UPDATE/DELETE on grade history and audit. It can update the factor's last accepted step and cannot update its ciphertext. |

The suite checks challenge expiry, unauthenticated pending sessions, concurrent acceptance of at most one use, single-use recovery, factor replacement and trusted key rotation, wrong/missing keys, account isolation, CSRF and session revocation, role-bound step-up, invalidation of pre-upgrade sessions and the mobile enrollment flow. The first mobile run revealed an overflowing recovery-code list at 375 px. The code wrapping fix passed the same browser assertion after correction. The initial restore harness used the wrong Compose flag. The corrected probe completed from a separate clean source volume.

Runner logs and the backup stay in ignored `.local/v3-u8a-*` paths. No generated keys, session values, QR or provisioning images, or code values are included here. [Identity design and operator procedure](../../../docs/upgrade/adr/0003-factor-and-session-assurance.md)
