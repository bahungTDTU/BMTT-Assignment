# R2 local release verification

Date 2026-12-05. The candidate is the local V3 working tree based on `51253aee2dce9507e87984efae9c2031da6134b0` on `upgrade/urs-enterprise`. The preliminary ZIP had 272 entries, 1,661,343 bytes and SHA-256 `baef3903d6a620fe8425060a1d62fc336bb4739a5954da69eb1c682edfd0ecb0`. Tests, launch and recovery ran against a clean extraction. The [runtime manifest](runtime-sha256.json) covers 95 runtime and test inputs and has SHA-256 `2470d5cf16e4225519c7b296458b40fff28189c8ab78ddb70f1a0632e1a6fec3`.

## Regressions and workflows

| Check | Actual result |
|---|---|
| Native `python -m pytest -v --tb=line --junitxml` on Windows/Python 3.12/Edge | Exit 0, 134 passed in 48.66 s, zero failures and skips. All 89 R0 case names matched and T01–T53 were present. [Sanitized JUnit](native-junit.xml) |
| Linux/Chromium `docker compose --profile test run --build --rm -T tests` | Exit 0, 134 passed in 37.86 s, zero failures and skips. Code copied into the test image from the extraction. |
| Clean launcher, Django checks and migration drift | Two healthy demo services, db and web. `manage.py check` had zero issues and `makemigrations --check --dry-run` found no changes. |
| `scripts/smoke_demo.py` in the Compose demo and on restored HTTPS in Edge | Five roles, authorized grade write and visibility, Administrator grade denial, account revocation, own-session revocation, withdrawal and Auditor event inspection all passed. Mobile sign-in stayed within 375 px. |
| Literal assignment coverage | T04 matched the instructor scenario. The project owner accepted the defensive T18/T19 checks to proceed. Literal T18 and T19 remain partial. [Assignment matrix](../../../docs/traceability.md#mandatory-test-comparison) |

## Staging, migration and recovery

- Fresh staging repeated `setup_urs --demo` with exit 0 and no pending migrations. Exactly db, web and proxy were healthy. The TLS 1.3 certificate and hostname, readiness, HSTS, no-store, cookie flags, generated request ID, generic invalid-host HTTP 400 and scoped Student sign-in passed. The restored db, web and proxy UIDs were 999, 10001 and 101.
- Restored the original 70,494-byte U5 synthetic archive with `local_recovery.py`. All 13 initial fingerprints matched the archived source receipt. After current migrations, all 12 historical business fingerprints remained identical and 15 current persistent tables were recorded. HTTPS Student sign-in passed. The first isolated target also refused an occupied destination and an invalid archive checksum.
- Used `check_identity_restore.py` on two additional extracted staging projects. The current 81,442-byte archive matched all 15 table fingerprints after restore. HTTPS accepted the restored authenticator and an unused recovery code and rejected the consumed code. The target received the source encryption configuration through private local provisioning. The trusted interactive recovery and key rotation test cases ran in both suites.
- Created a checkpoint covering two audit rows before the MFA exercise. On the restored database, the operator supplied the independent public key and the receipt `4c3ca59177712ea6c83a17495d90f4834d571209ff4f1e4faeb8d975dee52810`. Verification found 2 intact, 0 changed, 0 missing and 9 uncheckpointed rows. The uncheckpointed rows reflect later activity. Mutation, missing rows and stale receipt behavior also passed in the suite.
- The running `urs_app` had no database CREATE/TEMP and no audit or grade-history UPDATE/DELETE. It could update the TOTP replay step but not the ciphertext. Enrollment previews allowed SELECT/INSERT/DELETE. The restored readiness probe returned exit 0 after correcting its invocation. The first ACL probe used outdated table/column names and the corrected read-only check passed. No application code was changed by either correction.
- The earlier exact-entry on-volume migration and key checks are retained in [U8A](../2026-12-05-v3-u8a/verification.md). The unchanged outage/recovery and local workload receipts are in [E2](../2026-12-05-v3-e2/verification.md). The 50-screen-pair accessibility review is in [E1](../2026-12-05-v3-e1/verification.md).

## Scope

The full execution logs, keys, temporary environment files and database archives remain in ignored `.local/` paths. All data and credentials used for the exercises were generated for isolated local projects. The existing HTTPS loopback HSTS subdomain and preload warnings remain documented. Candidate-hosted CI, independent production review and formal assignment handoff were pending at R2.

## Dependency and image review

`pip-audit --strict -r source/requirements-staging.txt` returned exit 0 with no known vulnerabilities. Docker Scout 1.28.0 reported zero critical and high findings for the inspected local `linux/amd64` builds. Each scanner reference used the image name recorded in the running container and the tag identity stayed constant during its scan. Docker Desktop exposes a separate tag and running-container identity for the database image. Both are recorded below.

| Staging service | Running container image | Scanner image tag ID | Exit |
|---|---|---|---|
| db | `sha256:66dd794906f2eda7b2598e2dfd9533fa29af458b89f1038979d9dccc415a1c12` | `sha256:af3d94f5c637ca448facd48b84150e0ce6d1b8bf614c1b69eb89528156256901` | 0 |
| web | `sha256:88c295b8dfcf6fc526ca8199eeb8e8efce08ef8734fa4e0d02c17565c63bfceb` | Same | 0 |
| proxy | `sha256:c3914836099707d53d789dc01873a00d634f4e3a46ded11dd9bce6a7f3076f69` | Same | 0 |

The R2 gate decision is recorded in the [release checklist](../../../docs/upgrade/release-checklist.md). Local advisory searches cover known issues in the inspected dependencies and built images.
