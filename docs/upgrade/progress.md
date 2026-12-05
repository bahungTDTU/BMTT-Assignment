# Enterprise upgrade progress

## Baseline reconciliation · 2026-12-05

- Base commit `352a4dc8b71303263a8a98868408dadb611068e1`.
- Workspace inspection found no previous `docs/upgrade/progress.md` in the checkout, local branches, worktrees or reachable Git history. `PROJECT_STATUS.md` describes the delivered assignment baseline.
- Preserve the user's untracked `PROJECT_STATUS.md` and all historical submission evidence. Enterprise verification uses separate paths under `evidence/enterprise/`.
- The recorded upgrade checks were performed locally. Instructor approval of the existing stack, official submission identifiers, genuine contribution PDFs and the video remain pending.

| Stage | State | Evidence or next gate |
|---|---|---|
| U0 Baseline | VERIFIED | Original 53 cases passed on Windows and in Compose. The five-role Compose smoke passed from fresh synthetic setup. |
| U1 Stabilize | VERIFIED | Seven targeted cases passed after the fix. All 60 passed on Windows and Compose. Fresh setup, smoke, rerun and effective grants verified. |
| U2 UX foundation | VERIFIED | Role-scoped workspace, keyboard focus and mobile worklist verified. Both full test environments passed 70/70. |
| U3 Academic lifecycle | VERIFIED | Verified legacy migration, scheduled offering and transcript through Chromium, plus grade and withdrawal concurrency. [U3 evidence](../../evidence/enterprise/README.md#u3) |
| U4 Identity and security operations | VERIFIED | Verified idle and absolute limits, other-session revocation, interactive owner recovery, Auditor filters and runtime grants. Final full regression passed 86/86 in both environments. [U4 evidence](../../evidence/enterprise/README.md#u4) |
| U5 Runtime and DevSecOps | VERIFIED LOCALLY | HTTPS staging, measured backup and restore, restored login and runtime grants verified. Hosted CI and image review limitations are recorded below. [U5 evidence](../../evidence/enterprise/README.md#u5) |
| U6 QA, workload and accessibility | VERIFIED LOCALLY | Both regressions passed 89/89. Scoped accessibility passed after a mobile target-size fix. The 10-user warm-read server p95 was 27.95 ms. [U6 evidence](../../evidence/enterprise/README.md#u6) |
| U7 Capstone and release | VERIFIED FOR LOCAL REVIEW | Eight-page report, assignment traceability, clean-extracted tests and local review ZIP verified. Official submission and release gates remain open. [U7 evidence](../../evidence/enterprise/README.md#u7) |
| U8 Advanced options | DEFERRED | Consider only after the core release gates. |

## Resume

The current continuation begins at [V3 R0](#v3-r0--2026-12-05). The project owner confirmed the existing stack as an approved engineering assumption. See [V3 GitHub verification](#v3-github-verification--2026-12-05) for the published candidate and the [release checklist](release-checklist.md) for the remaining submission inputs.

## U0 verification · 2026-12-05

- Created local branch `upgrade/urs-enterprise` at the verified baseline and kept `PROJECT_STATUS.md` intact.
- Windows PostgreSQL test database and Edge. `python -m pytest --collect-only -q` found 53 cases. `python -m pytest -v --tb=line --junitxml=.local/enterprise-u0-junit.xml` passed 53/53.
- Fresh Docker project `urs-enterprise-u0`. Compose config validation, `run --build --rm -T tests` (53/53), and `run --build --rm -T smoke` (five roles and mobile sign-in) passed.
- Existing upgrade compatibility evidence remains separate from these baseline reruns. No code or database schema changes were used for the baseline test runs.
- U1 verification begins with seven targeted tests under `tests/test_enterprise_stability.py`. The Windows run with `--tb=no` captured seven failures before the application fixes.

## U1 verification · 2026-12-05

- Updated `setup_urs.py` to refuse a runtime role with incompatible login/elevation attributes, role memberships or object ownership, and to reset database-level privileges. The existing SQL role matrix remains canonical.
- Updated `http.py` and middleware ordering to apply safe cache directives on generic errors. The 500 template no longer depends on the request's session or authentication context.
- `python -m pytest tests/test_enterprise_stability.py -v --tb=line` passed 7/7. The full Windows tests and Linux Compose tests with the working source mounted read-only each passed 60/60. Original T01–T53 remain present.
- On a fresh isolated project `urs-enterprise-u1`, Compose `up --build --wait web` passed, and the existing Chromium smoke passed under the normal web service. Repeat setup preserved the observed synthetic account, student, enrollment, grade and audit totals. A runtime connection showed no database CREATE, TEMP, or audit column UPDATE and could INSERT an audit row under the applicable grants.
- No migration or new application grants were needed. The upstream CI result remains the published baseline run. See [U1 evidence](../../evidence/enterprise/README.md#u1).

## U2 verification · 2026-12-05

- Added shared workspace navigation and role-scoped aggregates in `source/urs/workspaces.py`. Each overview uses existing policy selectors or authorized event/account metadata. The Auditor overview covers the previous 24 hours.
- Updated the template shell, tables and CSS with keyboard focus, active navigation, scoped result counts, filter reset and mobile worklist sizing. Routes, database schema and role permissions were preserved.
- `python -m pytest tests/test_enterprise_workspace.py -v --tb=line` passed 10/10 on Windows and in the Compose test service. The representative Registrar desktop and 390 px mobile screens were captured and reviewed. The final mobile test verifies whole-page reflow and that the sample records table displays all columns, including its row action.
- Final full pytest runs passed 70/70 on Windows/Edge and 70/70 on Linux/Chromium, including all 53 original cases. The five-role Chromium smoke passed against the rebuilt normal web container. Native Django system checks and migration drift checks passed.
- The original assignment artifacts and historical evidence are preserved. See [U2 evidence](../../evidence/enterprise/README.md#u2).

## U3 verification · 2026-12-05

- Added catalog and term modeling to the existing offering identities, withdrawal metadata, optimistic grade revisions and private transcript/history views. Trusted `manage_catalog` provisions dated terms, offerings and lecturer assignments. [Academic modeling and lock order](adr/0001-academic-identity-and-grade-history.md)
- Upgraded a synthetic database installed from `352a4dc8b71303263a8a98868408dadb611068e1` with `python source/manage.py setup_urs --demo`. Migration `0003_academic_history` preserved all eight group counts and SHA-256 comparisons. Three legacy offerings retained their IDs, two grade snapshots matched the last recorded marks and one historical withdrawal kept an unknown date.
- The six initial targeted cases passed. The full stage run passed 76/76 on Windows and 76/76 in Linux Compose. A fresh Chromium run on `SE305-F26-01` passed through all five roles, including the lecturer's grade history, student's transcript and withdrawal. The final regression also verified a simultaneous withdrawal and grade edit using the same enrollment lock.
- Legacy grade history starts with migration snapshots. Term phases are explicit operator metadata and the established role and enrollment rules govern access. [U3 commands and evidence](../../evidence/enterprise/README.md#u3)

## U4 verification · 2026-12-05

- Added a 30-minute idle limit, eight-hour absolute limit and bulk revocation for other sessions from the current account. The trusted PostgreSQL owner can recover an enabled account through an interactive prompt. [Identity design and limitations](adr/0002-session-lifecycle-and-audit-explorer.md)
- Added typed audit events for session revocation, recovery and catalog/teaching changes, server-generated request UUIDs, scoped event details and paginated UTC date, actor, event, result and request ID filters. The policy view remains read-only.
- Applied `0004_identity_audit` and `0005_catalog_audit` on the synthetic legacy database. Eight digests still matched after repeating setup. The original demo password remained valid and the historical audit row kept its empty correlation field. `manage.py check` and `makemigrations --check --dry-run` passed. Updated `database/schema.sql` from PostgreSQL 16.14.
- Final `python -m pytest -v --tb=line` runs passed 86/86 in Windows/Edge and Compose/Chromium, including T01–T53. Fresh project `urs-enterprise-u34-final` passed web health, repeat setup and the five-role browser smoke on a dated offering. A real terminal recovery verified both hidden prompts, rejection of the prior password and session, and successful replacement authentication.
- The web container authenticated as `urs_app`. It can append audit and grade history and lacks update and delete privileges for those tables. It also lacks catalog insert and term update privileges. Repeating a trusted assignment generated one event across both calls. [U4 logs and evidence](../../evidence/enterprise/README.md#u4)
- Existing sessions need a fresh sign-in after upgrade. MFA, per-device session inventory and additional re-authentication for bulk revocation are deferred. At the U4 checkpoint, U5–U7 and the team submission inputs remained open.

## U5 verification · 2026-12-05

- Added the separate [HTTPS staging runbook](operations-runbook.md), `compose.staging.yaml`, non-root Gunicorn and Nginx over a shared Unix socket, and internal PostgreSQL 16.16. Only Nginx publishes a port on loopback. Fresh storage and repeated setup both worked with separate owner and runtime credentials.
- Verified TLS 1.3 against the generated loopback certificate, collected CSS, HSTS, Secure and HttpOnly cookies, an invalid-host rejection and safe request correlation. `manage.py check --deploy` reported only the documented loopback warnings `security.W005` and `security.W021`. `makemigrations --check --dry-run` reported no changes.
- Created a real 70,494-byte custom archive from `urs-stage-u5-origin` in 0.45 seconds and restored it into the fresh database volume for `urs-stage-u5-verified` in 4.53 seconds including database startup. All 13 persistent table counts and SHA-256 digests matched, including 31 audit records. The restored database started without sessions, quota buckets or an application runtime role. Trusted setup reconstructed the role and grants. Verified HTTPS sign-in and protected pages at 16.06 seconds from destination startup. Restore rejected both an occupied target database and an invalid archive checksum. The archive remains under ignored `.local`.
- The restored web service ran as UID 10001 and connected as `urs_app`. Its audit access is append-only. Real attempted audit UPDATE and DELETE were denied. During a controlled PostgreSQL stop, liveness stayed at HTTP 200 and readiness returned a minimal HTTP 503. Restart restored readiness and sign-in.
- Both the Windows/Edge and Linux/Chromium full suites passed 89/89, including the 53 original assignment cases. The five-role Edge flow passed through HTTPS on the restored data. Scanner triage replaced the vulnerable base components used by staging and updated OpenSSL on all three staging images. Python dependency audit found no known advisories in the staging requirements. [Scanner scope and remaining reports](../../evidence/enterprise/2026-12-05-u5/security-scan.md)
- Extended the GitHub workflow with a dependency scan, staging startup, deployment checks, trusted HTTPS and an empty-volume recovery comparison. The equivalent local steps ran here. The PostgreSQL base layer still triggers a scanner finding for the removed `gosu` binary, which remains a release review item. The hosted workflow, public deployment and team submission inputs remain open. [U5 evidence](../../evidence/enterprise/README.md#u5)

## U6 verification · 2026-12-05

- Ran the full `python -m pytest -v --tb=line` regression before and after the accessibility correction. Both final runs passed 89/89 on Windows/Edge and Docker/Chromium, with all original 53 cases retained. The five-role Edge flow passed on the full synthetic staging project. Django checks and migration drift checks passed.
- The first axe pass found undersized row actions in the Student records and Accounts tables at 390 px. Increased the minimum action height to 28 CSS px and added bounding-box assertions to the existing browser regression. The final run covered 40 screen and viewport pairs, with zero axe violations, zero incomplete automated results and no page overflow. All 16 companion checks passed, covering keyboard and focus, error association, contrast, 320 px reflow and browser Back after logout or role switch. Reviewed actual desktop and mobile captures. [Accessibility scope and limitations](accessibility-review.md)
- Seed `20261205` created 1,000 synthetic students, 50 lecturers, 100 offerings, 5,000 enrollments and 15,020 labeled audit fixture rows in the separate `urs-stage-u6-full` project. The real HTTPS workload used 10 actors and recorded 392 requests, with zero unexpected statuses, zero HTTP 5xx and complete server correlation. The 240 warmed GETs achieved 90.09 requests/s and 27.95 ms p95 in Django, compared with 130.84 ms p95 at the client. The separate ten-login wave reached 808.11 ms client p95. All eight mixed-workload grade saves produced matching audit events and the expected revisions. [Workload method and results](performance-plan.md)
- The same worklists used five or six SQL queries on small, intermediate and full fixtures under `urs_app`. The sampled filtered audit list and assigned roster used the existing timeline and enrollment indexes. The local workload is short and does not establish production capacity.
- The full synthetic staging instance used HTTPS loopback port 58774. It was stopped after verification and its data volume was retained. Source changes and evidence are on `upgrade/urs-enterprise`. Hosted CI, release review and human submission gates remain open. [U6 evidence](../../evidence/enterprise/README.md#u6)

## U7 verification · 2026-12-05

- Read the original eight-page assignment. Updated `docs/report.md`, regenerated the eight-page A4 `report.pdf` and refreshed the data-flow diagram. Reviewed all rendered pages and checked text bounds and page numbering. [Report proof](../../evidence/enterprise/2026-12-05-u7/report-pages.png)
- Reconciled the original tasks, test categories and T01–T20 with [assignment traceability](../traceability.md). T04, T18 and T19 remain documented as partial matches to the exact instructor scenarios. The five authentication, ten authorization, three input-validation and two audit category minimums are demonstrated by the recorded cases. The suite retains 33 original additions, T21–T53.
- The first clean extracted run found one hidden E-ID-10 dependency. A fresh cluster lacked the `urs_app` role assumed by the recovery test. Moved the existing role fixture into shared test setup and used it in the failing test. The focused fresh-role check passed. Native Windows/Edge and clean extracted Docker/Chromium then passed **89/89** each, with all T01–T53 retained. The five-role clean browser flow and a separate extracted HTTPS staging startup passed. [Clean run logs](../../evidence/enterprise/README.md#u7)
- Updated the system requirements and design, risk review, demo outline, evidence index and [G01–G15 release checklist](release-checklist.md). Produced a neutral review ZIP at `output/URS_U7_REVIEW.zip`. The archive checks cover report page count, technical paths, runtime payload equality with tested source, ZIP integrity and exclusion of private artifacts. A separate output receipt records the final SHA-256.
- Official submission awaits instructor approval, actual class/group/student identifiers, three contribution PDFs and a verified video link for a recording of at most eight minutes. Hosted CI and the PostgreSQL image distribution review were open at the end of this stage.

## Release follow-up · 2026-12-05

- GitHub Actions passed the `compose` and `staging` jobs on the U0–U7 PR head `74e98cb` and passed on merge commit `67a9d24` on `main`. The follow-up adds verification on pushes to `upgrade/urs-enterprise`. [PR run](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47403761415) · [Main run](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47403789293)
- Verified that a clean demo runs only `db` and `web` after one-time setup. The test container removed itself after the five-role Chromium workflow. HTTPS staging uses `db`, `web` and `proxy` while `setup` exits after provisioning. Historical stopped containers and data volumes were preserved. [Container guide](../../README.md#docker-container-count)
- Rebuilt the staging database image as a single filesystem layer to remove the inherited `gosu` layer from distribution. Docker Scout reported zero critical and high findings on the tested `linux/amd64` image. The U5 sample archive restored into a new volume. All 13 table fingerprints matched after the rebuilt database image restarted, and HTTPS Student sign-in passed. [Release evidence](../../evidence/enterprise/2026-12-05-release/verification.md)
- Started staging on an empty database and checked for migration drift. In a separate empty test project, the documented `setup_urs --demo` step seeded synthetic users before startup, and HTTPS Student sign-in passed. The workflow now checks that login on both fresh and restored staging and asserts that the running database image omits `gosu`.
- Regenerated the eight-page A4 report, rendered and reviewed all pages, and retained the original U7 archive for comparison. Group submission requirements and the three partial assignment scenarios remain in the release checklist. [Checklist](release-checklist.md)

## Two-container demo · 2026-12-05

- Added and documented `python scripts/run_demo.py start`, `status` and `stop`. The launcher uses the selected Compose project and runs trusted setup as a one-off container. PostgreSQL keeps its own volume, while Django connects with `urs_app`. [Demo instructions](../../README.md#run-the-demo)
- Verified on Docker Desktop that a rejected demo password stops setup before `web` starts. Retrying with valid configuration left exactly `db` and `web`, both healthy. A synthetic catalog record persisted after stopping and restarting that same project.
- The launcher-backed demo passed 89/89 Linux/Chromium tests and the five-role browser flow. GitHub Actions now checks that the fresh demo project contains exactly two services and runs browser acceptance against that launcher. The previous full staging and Compose checks passed on commit `be4ea9b`. [Previous run](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47483673720)

## V3 R0 · 2026-12-05

- **VERIFIED_LOCAL** and **VERIFIED_CI** for the entry checkpoint `51253aee2dce9507e87984efae9c2031da6134b0`, `upgrade/urs-enterprise`. The worktree entered R0 with only the untracked `PROJECT_STATUS.md`, which remains untouched. Reconciled the V3 prompt, the predecessors, the original assignment and the historical ledger. The checkpoint has no schema or grants delta.
- Exit code 0 for native collection and both regressions. Windows/Edge collected and passed 89/89, including T01–T53, and Linux Compose/Chromium passed 89/89. Each had zero skips or failures. Fresh demo startup, five-role smoke, Django checks, migration drift and the runtime privilege query succeeded. The hosted checks for the same entry SHA passed.
- R1 starts with the three partial scenarios listed in [the checkpoint assessment](v3/checkpoint-assessment.md), which includes environment and command details. Group identifiers, real contribution PDFs and verified video are tracked separately. Existing stack approval is assumed per the project owner's instruction.

## V3 R1 · 2026-12-05

- **VERIFIED_LOCAL** for E3-ASG-04, E3-ASG-18 and E3-ASG-19. T04 now matches the assignment scenario. T18 and T19 remain partial against the literal scenarios. **BLOCKED** at the R1 assignment coverage gate. U8A through R3 have not started under the ordered roadmap.
- `upgrade/urs-enterprise`, entry HEAD `51253aee2dce9507e87984efae9c2031da6134b0`. R1 results cover the uncommitted test change identified by its digest in the evidence. The project status file and prior archives remain untouched. No application, migration or grant changes.
- Added the three tests in `tests/test_v3_assignment.py`. Updated the test plan, traceability and release checklist, and rendered and reviewed all eight A4 report pages. Focused and full runs returned exit code 0 in both environments. Windows/Edge and Linux Compose/Chromium each passed 92/92, including the 89-case baseline and T01–T53, with zero skips. A separate fresh two-service demo passed the five-role and mobile smoke. The first Playwright test harness failure and correction are recorded. [Commands and evidence](../../evidence/enterprise/2026-12-05-v3-r1/verification.md)
- Next gate action is to reconcile T18 and T19 with independently verified evidence or an accepted change to the assignment verification criteria. The locally verified R1 changes do not qualify a V3 release.

## V3 R1 progression decision · 2026-12-05

- The project owner accepted the executed defensive checks for T18 and T19 for progression. R1 is **VERIFIED_LOCAL** for the accepted engineering scope. Both literal assignment scenarios remain partial, and V3-02 still records that distinction. U8A is **IN_PROGRESS**. [Test comparison](../traceability.md#mandatory-test-comparison)

## V3 U8A · 2026-12-05

- **VERIFIED_LOCAL**. Optional TOTP, encrypted factor storage, single-use hashed recovery codes, trusted key rotation and replacement, scoped session inventory and individual/bulk revocation, and recent verification for sensitive actions. Existing accounts can continue using the password-only demo until enrolled. [ADR 0003](adr/0003-factor-and-session-assurance.md)
- The working branch is `upgrade/urs-enterprise` at entry HEAD `51253ae` with local changes. Migration 0006 adds four identity tables and new audit event values. Updated the canonical grants without giving the runtime audit/history mutation or key rotation privileges. Exported a fresh reference `database/schema.sql`.
- Exit 0 for both full regressions (108/108 each), fresh two-container startup, migration checks, five-role smoke, upgrade fingerprints and enclosed HTTPS backup/restore drill. The exact entry upgrade retained all 12 historical data fingerprints. All 15 persistent fingerprints matched on restore. Restored TOTP and unused recovery codes worked and the spent code stayed invalid. Corrected a mobile overflow and a verification-script issue before gate acceptance. [Results and scope](../../evidence/enterprise/2026-12-05-v3-u8a/verification.md)
- Hosted CI for the new work remains unverified. U8B starts with independently signed audit checkpoints and the Auditor's read-only security indicators.

## V3 U8B · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise` with entry HEAD `51253ae` and local R1–U8B changes. Added bounded Ed25519 checkpoint commands, an externally supplied key and expected receipt, read-only Auditor indicators, a UTC volume table and correlated request history. No migration or grant changes. [ADR 0004](adr/0004-audit-checkpoints.md)
- Native Edge and Compose Chromium both passed 114/114, with zero skips. The real restored database matched all nine independently covered entries. Negative tests verified tampered and missing rows, wrong keys, stale receipts and uncheckpointed late commits. The Auditor-only 375-pixel workflow passed. [Commands and results](../../evidence/enterprise/2026-12-05-v3-u8b/verification.md)
- The protected scope is the checkpoint's signed row set. External signer custody and continuous verification remain operational matters. U8C starts with scoped CSV and the Registrar's bounded enrollment preview.

## V3 U8C · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise` at entry `51253ae` with local changes. Implemented scoped Student and Lecturer CSV, formula-shaped cell neutralization, and a bounded, auditable Registrar enrollment preview and commit. Migration 0007 creates `EnrollmentPreview` and adds audit events. The runtime grant is SELECT/INSERT/DELETE on previews. Existing academic scopes and append-only audit grants remain intact. [ADR 0005](adr/0005-data-exchange.md)
- Windows/Edge and Compose/Chromium each passed 129/129, with zero skips. The runtime browser workflow confirmed a real enrollment through `urs_app` and downloaded the Student's scoped CSV. The schema reference comes from the migrated database. Corrected the header-action CSS regression before passing the full baseline. [Commands and results](../../evidence/enterprise/2026-12-05-v3-u8c/verification.md)
- U8D begins with an authorization and input-surface review, followed by dependency verification and scans of built staging images. No hosted verification or institutional deployment has been performed.

## V3 U8D · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise` with entry HEAD `51253ae` and local changes through U8D. Reviewed route and method scope, authentication, audit and new data boundaries. Fixed the stale import preview after role or account restoration. No migration or grants delta.
- Windows/Edge and Docker/Chromium each passed 131/131, with zero skips. pip-audit and the scoped secret check reported no findings. Loopback HTTPS passed, with two documented HSTS environment warnings. Docker Scout reported zero critical/high on the exact three inspected staging images, including the rebuilt web fix. [Findings, image IDs and scope](../../evidence/enterprise/2026-12-05-v3-u8d/verification.md)
- No confirmed unresolved high or critical issue was found in this supported local scope. E1 starts with scoped course and transcript navigation and actual mobile/keyboard checks. T18 and T19 retain their recorded literal limits.

## V3 E1 · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise`, entry HEAD `51253ae` and local E1 changes. Added scoped term/search navigation for assigned offerings and the transcript, grouped transcript results, matching downloaded CSV, roster totals, and a Registrar resume link for pending previews. No migration or grant delta.
- Windows/Edge and Docker/Chromium each passed 134/134. Browser review covered five roles over HTTPS, with 50 screen/viewport pairs, zero automated violations or overflow, and 16 manual checks passed. Two incomplete axe results on grouped transcript headers were inspected and recorded. Four synthetic captures document the actual UI. [Commands, scope and captures](../../evidence/enterprise/2026-12-05-v3-e1/verification.md)
- E2 starts with reproducibility, bounded operational logs and a comparable run of the historical workload.

## V3 E2 · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise`, entry HEAD `51253ae` and local E2 work. Pinned the demo PostgreSQL source, separated stable browser dependencies from changing test source, configured bounded container logs, added a local health probe and extended the backup helper with an explicit legacy fingerprint mode. No migration or grant changes.
- Fresh launcher ran two healthy services and the rebuilt test target passed six focused checks. The database outage/recovery exercise produced the expected health exit codes. Three real SPDX SBOMs were generated. [Operational evidence](../../evidence/enterprise/2026-12-05-v3-e2/verification.md)
- Ten actors ran 392 actual HTTPS requests over the U6 fixture. Zero errors or missing correlations. Warmed read p95 was 35.62 ms inside Django and 149.57 ms at the client, with 84.57 requests/s. Eight grade writes matched eight audit events. Query counts were bounded across the two measured datasets. [Performance comparison](v3/performance-comparison.md)
- R2 starts with the clean source package, cross-environment regression, recovery and release gates. Hosted verification remains pending for this local candidate.

## V3 R2 · 2026-12-05

- **VERIFIED_LOCAL** for the R2 technical candidate. Tested a clean extraction of the 272-entry preliminary review ZIP on `upgrade/urs-enterprise` based on `51253ae`. Native Edge and Compose Chromium each passed 134/134 with zero skips. All 89 historical case names and T01–T53 remain present. The two-container demo and restored HTTPS passed the five-role browser flow. [R2 evidence](../../evidence/enterprise/2026-12-05-v3-r2/verification.md)
- Fresh and repeated staging setup worked with three healthy non-root services. Original U5 restore and migration retained 12 historical business fingerprints. Current backup and restore matched all 15 persistent fingerprints and verified the enrolled authenticator, recovery-code use and runtime grants. Independent checkpoint verification found 2 intact, 0 changed, 0 missing and 9 later uncheckpointed rows.
- The Python staging dependency audit and Docker Scout scans of all three extracted staging images passed. The [gate checklist](release-checklist.md) retains partial literal T18/T19, the incomplete human submission inputs and pending candidate-hosted CI. R3 begins with the final report, extended dossier and neutral review ZIP. The final package must retain the R2-tested source manifest.

## V3 R3 · 2026-12-05

- **VERIFIED_LOCAL** for the engineering dossier, eight-page A4 report and neutral technical review package. All eight report pages were rendered and reviewed. Seven Mermaid diagrams rendered successfully. Updated the requirements, role matrix, test summary, operating handoff and 7:55 demo outline. [R3 evidence](../../evidence/enterprise/2026-12-05-v3-r3/verification.md)
- The release artifact is `output/URS_V3_REVIEW.zip`. A separate output receipt and checksum bind the checked package to its contents and to the 95 R2-tested files. The earlier archives remain intact. Review data and test evidence are synthetic.
- **PARTIAL** for official submission and literal T18/T19. The project owner's progression decision is recorded above. Official class/group/student IDs, genuine contribution PDFs, recording and accessible link remain open. Hosted CI is pending for the uncommitted V3 working tree. The qualifying checks were local.

## V3 GitHub verification · 2026-12-05

- **VERIFIED_CI** for `dcc1726e7edfa625656b29abbebf217c3a468504` on `upgrade/urs-enterprise`. The `URS verification` push run 47492323271, attempt 1, concluded **success** at 14:09:10 UTC+07:00. [Exact GitHub Actions run](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47492323271)
- **compose: success.** The two-container startup, security and integration test step, and five-role browser acceptance step each passed. [Job](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47492323271/job/145587633912)
- **staging: success.** The Python dependency audit, fresh HTTPS deployment and health checks, and restoration of a PostgreSQL archive into an empty database each passed. The restore step compared database fingerprints and verified restored sign-in. [Job](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47492323271/job/145587634085)
- Before push, all 105 staged paths were compared against the local review archive. All 95 runtime and test inputs matched in content. Git stored seven migration files with LF endings. The R2 raw-byte manifest and earlier review artifacts retain their recorded local scope.
- Hosted verification covers the workflow above. Literal T18 and T19 remain partial under the accepted engineering decision. Official identifiers, genuine contribution PDFs and an accessible demo recording remain pending.

## V4-00 · 2026-12-05

- **VERIFIED_LOCAL** at V3 base `43ac059` on `upgrade/urs-enterprise`. `dcc1726` is an ancestor and the intervening change is the CI ledger entry. Both historical V3 runs were checked live. No schema or grants change.
- Re-ran the baseline. Windows/Edge passed 134/134 after correcting the disposable fixture database name. Docker/Chromium passed 134/134. The fresh two-service demo, migrations, runtime least privilege and five-role browser smoke passed.
- Catalogued browser routes and reviewed 120 real screen/viewport pairs at 390, 768 and 1440 px. Captures cover shared pages and all five workspaces. The usability backlog records the observed mobile chrome, task navigation, worklist and form issues. [Verification and before images](../../evidence/enterprise/2026-12-05-v4-00/verification.md)
- V4-01 implements design tokens and a browser-tested shell/list/form/state slice. T04 exact coverage, accepted defensive T18/T19 scope and the pending literal and human submission items carry forward.

## V4-01 · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise` based on `43ac059`. Added local semantic tokens and layered CSS, a real desktop shell, and shared worklist, form and empty states. Added design and journey specifications tied to the actual routes. No schema or grants changes.
- Native focused tests passed 31/31 with zero skips after correcting a test-path typo in the command. Edge reviewed 120 screen/viewport combinations across desktop, tablet and mobile. Fixed table header alignment and repeated 80 desktop/mobile checks with zero whole-page overflow. [Verification and actual images](../../evidence/enterprise/2026-12-05-v4-01/verification.md)
- V4-02 begins mobile navigation, shared authentication, validation and errors on the same primitives.

## V4-02 · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise` based on `43ac059`. Implemented desktop/narrow navigation with a keyboard-controlled native drawer, current section context, inline account links, shared sign-in and factor challenge, password visibility, linked validation summaries and safe error references. No schema or grants change.
- Native Edge and Docker Chromium each passed 139/139. Fixed a password-label locator in the new tests, retained all historical assertions and made mobile tests use the new navigation. The final demo recorded 167 screen/viewport pairs and zero whole-page overflow. [Evidence and responsive captures](../../evidence/enterprise/2026-12-05-v4-02/verification.md)
- V4-03 starts the end-to-end Student journey, with linked scoped totals, enrollment filters, profile details, history and export presentation.

## V4-03 · 2026-12-05

- **VERIFIED_LOCAL** on `upgrade/urs-enterprise` based on `43ac059`. Student workspace links its actual counts to scoped filters. Profile distinguishes academic identity and editable contact, and transcript adds explicit table associations and visible export scope. Contact saves confirm on the next page. No schema or grants changes.
- 75 focused native tests passed after correcting the new test's CSRF setup. The live five-role Chromium smoke and 125 Edge screen/viewport observations passed. [Evidence and actual captures](../../evidence/enterprise/2026-12-05-v4-03/verification.md)
- V4-04 starts assigned offerings, scoped roster totals and safer grade editing/review.

## V4-04 · 2026-12-05

- **VERIFIED_LOCAL**. The Lecturer workbench uses real offering and roster counts, grade context, saved feedback, revision history and a safe stale-revision review action. No schema or grants changes.
- 71 focused native tests passed. Two real Edge browser sessions verified one successful grade save and an HTTP 409 on the stale save, with the winning grade retained. The final mobile status-label adjustment passed seven focused tests and 42 additional browser observations. [Evidence and screenshots](../../evidence/enterprise/2026-12-05-v4-04/verification.md)
- V4-05 starts the Registrar record detail, enrollment workbench and explicit CSV review workflow.

## V4-05 · 2026-12-05

- **VERIFIED_LOCAL**. The Registrar can review a scoped student detail, filter enrollment state, confirm status changes and follow read-only academic history. The CSV workflow explains limits, displays actual preview expiry, allows owner-only discard and shows the actual committed count. No schema or grants change.
- 76 focused native checks passed after narrowing an older browser locator to its navigation landmark. The regular synthetic demo and a separate fresh import project produced 130 browser observations in total. Actual invalid upload, discard and one-row commit succeeded through `urs_app`. [Evidence and actual captures](../../evidence/enterprise/2026-12-05-v4-05/verification.md)
- V4-06 starts the Auditor and Administrator workspaces plus the complete own-account security flow.

## V4-06 · 2026-12-05

- **VERIFIED_LOCAL**. Redesigned Auditor, Administrator and self-service security views. Implemented account directory filters, a role-scoped account detail and safe GET-only step-up continuation. The integrity panel clearly distinguishes signed evidence from unresolved browser-view status. No schema or grants changes.
- 91 focused native cases passed. Two real Edge projects produced 133 browser observations including actual authenticator enrollment, invalid-code handling and recovery sign-in. The five-role smoke passed after tightening its workspace locator while preserving whole-page cross-role denial checks. [Evidence and images](../../evidence/enterprise/2026-12-05-v4-06/verification.md)
- V4-07 starts filter context, dense table accessibility and the all-route consistency review.

## V4-07 · 2026-12-05

- **VERIFIED_LOCAL** for workflow changes and affected regression scope. All 50 named routes were reconciled against the inventory, including 41 HTML surfaces and nine CSV, JSON or redirect actions. Added scoped filter and roster return continuity, audit advanced filters and mobile access to dense tables. No schema or grants changes.
- 143 browser observations and the live five-role Edge smoke passed. Both full runs surfaced one Auditor period context compatibility failure after the UI update. Restored the context contract and reran 15 affected cases successfully on both environments. The full candidate rerun belongs to V4-09. [Evidence and actual captures](../../evidence/enterprise/2026-12-05-v4-07/verification.md)
- V4-08 starts expanded axe/keyboard review, exact-workload comparison and the redesigned-surface security review.

## V4-08 · 2026-12-05

- **VERIFIED_LOCAL** for expanded QA and synthetic performance. Edge over staging HTTPS recorded 238 distinct screen/viewport pairs over five widths, with zero axe violations, incomplete checks, whole-page overflow or unexpected asset errors. The separate E1 companion passed 50 pairs and all 16 behavioral/manual checks. Screen reader and physical-device review remain outside this evidence. [QA evidence](../../evidence/enterprise/2026-12-05-v4-08/verification.md)
- Removed a redundant roster term lookup and passed seven directly affected tests. Final small/full roster profiles both returned to eight queries. Three final 392-request trials all completed without unexpected responses, 5xx or missing timing correlation. Actual audit events matched all 24 committed grade writes. Median warmed Django p95 was 34.93 ms. [Performance comparison](v4/performance-comparison.md)
- V4-09 begins with exact clean-extracted source, complete cross-environment regression, isolation/restore, and candidate dependency and image receipts. No schema or grants change.

## V4-09 · 2026-12-05

- **VERIFIED_LOCAL** for release qualification. Fresh extraction of the preliminary ZIP bound 117 runtime and test inputs and passed 150/150 each on Windows/Edge and Docker/Chromium. All 134 V3 test names remain. The launcher reached two healthy services, rejected a weak synthetic password before starting the web service and passed a five-role Chromium smoke.
- Verified V3-to-V4 restart and repeat setup with 15 matched table fingerprints. A second in-place run preserved enrolled MFA, grade revisions and a pending CSV preview, verified recovery-code consumption and revoked a carried-over browser session. A separate 81,433-byte backup restored all 15 fingerprints, accepted existing MFA and passed five-role HTTPS Edge acceptance and independent signed checkpoint verification.
- Verified safe runtime privileges, database outage/recovery, a safe browser 500 and 320 px long-record reflow. Docker Scout v1.28.0 exited 0 for Critical/High across all three exact staging images. SPDX receipts and the Python dependency check were recorded. Hosted V4 CI and literal T18/T19 remain open. [Qualification evidence](../../evidence/enterprise/2026-12-05-v4-09/verification.md)
- V4-10 begins with the assignment PDF, extended dossier, browser screenshot atlas, demo outline and final neutral ZIP.

## V4-10 · 2026-12-05

- **VERIFIED_LOCAL** for the V4 review handoff. Rebuilt and visually checked all eight A4 report pages, kept the existing DFD byte-for-byte, and rendered the active role and session sequence. Added the screenshot atlas, product acceptance matrix, release gates, reviewer walkthrough and 7:55 demo outline. [Handoff and PDF evidence](../../evidence/enterprise/2026-12-05-v4-10/verification.md)
- A new 375 px five-role Edge check passed keyboard open, Escape, focus return, current navigation and reflow. The assembled review ZIP passed path, CRC and privacy checks plus all 117 runtime/test hashes. The fresh extraction reached exactly two healthy demo services, passed migration drift and system checks, and completed the five-role Chromium smoke. The detached receipt accompanies the exact final ZIP.
- At local handoff, hosted V4 CI was **NOT RUN**. Official submission stays **BLOCKED** on identifiers, real contributions and a verified video of at most eight minutes. T18/T19 retain their separate literal verification limits. [Release gates](v4/release-gates.md)

## V4 GitHub verification · 2026-12-05

- **VERIFIED_CI** for implementation commit `8ad7c7c892541373b95d2ba518e38cd35b755e9d` on `upgrade/urs-enterprise`. The `URS verification` push run 47515956751, attempt 1, concluded **success** at 18:46:36 UTC+07:00. [Exact GitHub Actions run](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47515956751)
- **compose: success.** The launcher verified exactly two demo containers. The security and integration suite and five-role Chromium acceptance steps passed. [Compose job](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47515956751/job/145661432244)
- **staging: success.** The dependency advisory check, fresh HTTPS deployment and health checks, and restoration of a PostgreSQL archive into an empty database passed. The restore step compared database fingerprints and verified restored sign-in. [Staging job](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47515956751/job/145661432392)
- Compared all 164 staged paths with the V4 review ZIP. All 117 runtime and test inputs matched in content, with seven line-ending normalizations in Git. The local package and raw-byte manifest retain their original checksums.
- Hosted verification covers the steps above. The 238-pair accessibility matrix remains local evidence. The literal T18/T19 scenarios, official identifiers, genuine contribution PDFs and verified video remain open.

## V4 merge to main · 2026-12-05

- [PR #2](https://github.com/bahungTDTU/BMTT-Assignment/pull/2) merged `upgrade/urs-enterprise` into `main` after the PR-specific `compose` and `staging` jobs passed at 19:08:55 UTC+07:00. The PR run used source `793352b4da7e909b8f51279a61ccb56b20711182` and base `67a9d24b8d313ff7d13ec93d6f32517640e67352`. [Pull request CI](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47517796100)
- The actual [merge commit](https://github.com/bahungTDTU/BMTT-Assignment/commit/c29ac42c1e877c848c246564c8850ecfbbf2ee0c) has the expected two parents and the same tree as the tested PR merge ref `0ab914ce67aedbb65f5d48d383bf77ef4169262e`.
- **VERIFIED_CI** for actual merge commit `c29ac42c1e877c848c246564c8850ecfbbf2ee0c`. The `URS verification` push run 47518176107, attempt 1, on `main` concluded **success** at 19:12:37 UTC+07:00. [Exact merge run](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47518176107)
- **compose: success.** Two-container launcher, security and integration regression, and five-role Chromium browser acceptance passed. [Job](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47518176107/job/145668315671)
- **staging: success.** Dependency advisory checks, HTTPS staging and health checks, archive restore with fingerprint comparison, and restored sign-in passed. [Job](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47518176107/job/145668315889)
- The local accessibility matrix remains separate evidence. The literal T18/T19 scenarios and official submission materials remain open.

## Final assignment closure · 2026-12-05

**VERIFIED_LOCAL** for literal assignment coverage. T54–T55 passed for T18, and T56–T57 passed for T19. This closes the assignment coverage gaps recorded at the earlier gates. Official identifiers, genuine contribution PDFs and an accessible video remain pending. The final Compose/Chromium suite recorded 158 collected, 158 passed, 0 failed, 0 skipped. [Final verification](../../evidence/final/2026-12-05/verification.md)
