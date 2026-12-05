# V4-09 release qualification

Executed 5 December 2026 on branch `upgrade/urs-enterprise`. The qualification candidate was a working-tree package based on `43ac059ab738da2eeaac96e5c4245554d0eef045`. The prior implementation checkpoint is `dcc1726e7edfa625656b29abbebf217c3a468504`.

## Exact extracted inputs and regression

| Item | Actual result |
|---|---|
| Preliminary review ZIP | 380 files, CRC and extraction passed, SHA-256 `027cdb5569ff2214aad685e425d6f166d2cd8d6506b8576414812fa41b97eae5` |
| [Runtime and test manifest](runtime-sha256.json) | 117 byte-exact inputs, manifest SHA-256 `7f530828447d4fac3fd8afdc372917bdd5233c800126270e2220ad38e6041134` |
| Windows/Edge and disposable PostgreSQL | 150 passed, zero errors, failures or skips in 63.50 s. [JUnit](native-junit.xml) |
| Linux Compose/Chromium and test PostgreSQL | 150 passed, zero errors, failures or skips in 46.82 s |
| Historical inventory | All 134 V3 test names present, including T01–T53 and the original 89-case baseline. Literal T18/T19 remain partial. |
| Launcher | Fresh synthetic demo reached exactly two healthy services. `start`, `status` and `stop` passed. Invalid weak demo password failed trusted setup before web startup. |
| Live workflows | Five-role Chromium acceptance passed on the extracted demo. Five-role Edge acceptance passed on restored HTTPS. |
| Django and SQL | Django system checks and migration drift passed. Real `urs_app` has no CREATE/TEMP, no UPDATE/DELETE for audit or grade history, and no unintended writes to factor ciphertext or preview rows. |
| Staging | Three healthy services after fresh and repeated setup, loopback TLS 1.3, protected cookie/cache headers, local static assets and safe invalid-host response. Django deploy check retained documented W005 and W021. |

## Upgrade, recovery and error states

- Started a previously installed synthetic V3 volume with the extracted V4 candidate. All 15 persistent-table fingerprints matched before and after, including after repeat setup and restart. The original Student account signed in and read its own S-001 transcript. The schema and SQL grants are unchanged.
- A separate in-place run installed the exact `dcc1726` implementation first. After enrolling an authenticator, using one recovery code and creating an authorized pending CSV preview in Edge, all 15 fingerprints remained identical across the upgrade, including the encrypted factor, seven remaining recovery verifiers and grade revisions. The old signed-in browser retained S-001 access until revocation, the used recovery code failed, an unused one worked and the original owner resumed and discarded the preview. The discarded preview returned 404. The first probe mistakenly expected the consumed verifier to remain in the database. The corrected fresh probe confirmed V3 and V4 delete it on use.
- The current staging backup was 81,433 bytes. The end-to-end recovery probe took 24.81 seconds, including enrollment, backup, setup, restore and authenticated checks. All 15 persistent fingerprints matched in a fresh isolated target. The original encrypted authenticator and an unused recovery code worked. The consumed code remained invalid. Wrong checksum and occupied target were both refused.
- The archive contained no data entries for web sessions, tracked sessions, login quotas, pending identity challenges or CSV previews. The independent Ed25519 receipt verified 2 intact, 0 changed, 0 missing and 9 later uncheckpointed events. The verifier used the public key and expected checkpoint identifier.
- During controlled PostgreSQL outage, readiness check exited 1 and a protected request rendered the generic HTTPS 500 with request reference and no-store. Readiness returned exit 0 on recovery. Actual Edge captures show the [generic error at 390 px](ui/unavailable-390.png) and [synthetic long-name record at 320 px](ui/long-record-320.png).

## Dependency, assets and exact image review

Docker Scout v1.28.0 exited 0 for the Critical/High filter on all three running staging image IDs (`linux/amd64`). Each image has a generated SPDX 2.3 SBOM with a recorded checksum. The staging PostgreSQL image ran non-root and contained no `gosu`. `pip-audit --strict` reported no known vulnerabilities for the reviewed Python environment. [Image and SBOM receipts](image-and-sbom-receipts.json)

The archive path and content review covered env/key/dump/log/session exclusions, private patterns, canonical paths and executable inputs. V4's new UI assets are project CSS/JavaScript and system fonts. No third-party fonts, scripts, UI images or interactive dependencies were added. SPDX receipts record packages for follow-up. A comprehensive transitive license policy review remains open.

These are local candidate results. Hosted V4 CI and official submission remain open.
