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

Use the [release checklist](release-checklist.md) when the team can confirm instructor approval, official identifiers, individual contribution PDFs and the video link. Track the three partially matched mandatory scenarios, hosted CI and the container release review separately from local verification. U8 remains deferred.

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
