# Enterprise verification evidence

All runs below used generated synthetic records. The [original assignment evidence](../evidence-index.md) remains separate. Dates use the Asia/Saigon workspace timezone.

## U0

Run date 2026-12-05. Application revision `352a4dc8b71303263a8a98868408dadb611068e1`.

- Windows with PostgreSQL 16.14 and Edge. [Collected IDs](2026-12-05-u0/collection.txt), [53/53 pytest](2026-12-05-u0/native-pytest.txt), [JUnit](2026-12-05-u0/native-junit.xml)
- Linux with PostgreSQL 16 and Chromium in the isolated Compose project `urs-enterprise-u0`. Logs retain the test output and smoke milestones. [53/53 pytest](2026-12-05-u0/compose-pytest.txt), [five-role smoke](2026-12-05-u0/compose-smoke.txt)

## U1

Run date 2026-12-05. Working changes on `upgrade/urs-enterprise` applied to the U0 commit.

- [Seven failures on baseline application code](2026-12-05-u1/red.txt) and [seven passing focused checks after correction](2026-12-05-u1/focused.txt).
- [60/60 Windows](2026-12-05-u1/native-pytest.txt), [JUnit](2026-12-05-u1/native-junit.xml) and [60/60 Compose](2026-12-05-u1/compose-pytest.txt). The Compose test service reused the baseline browser/dependency image with source and tests mounted read-only.
- [Five-role smoke with the actual web runtime](2026-12-05-u1/compose-smoke.txt) and [repeat setup and runtime grant verification](2026-12-05-u1/runtime-and-repeat-setup.txt) on the isolated U1 project.

## U2

Run date 2026-12-05. U2 working changes on `upgrade/urs-enterprise` applied to the U0 commit.

- [70/70 Windows](2026-12-05-u2/native-pytest.txt), [JUnit](2026-12-05-u2/native-junit.xml) and [70/70 Compose](2026-12-05-u2/compose-pytest.txt). Focused workspace tests passed 10/10 on [Windows](2026-12-05-u2/focused-windows.txt) and in [Compose](2026-12-05-u2/focused-compose.txt).
- [Five-role smoke](2026-12-05-u2/compose-smoke.txt) used the rebuilt web container with real runtime grants.
- [Registrar overview at 1440×900](2026-12-05-u2/screenshots/registrar-workspace-1440x900.png) and [Registrar records at 390×844](2026-12-05-u2/screenshots/registrar-records-390x844.png) were captured by Edge with synthetic records. [Selected palette contrast calculations](2026-12-05-u2/contrast.txt)

## U3

Run date 2026-12-05. [Stage commands and results](2026-12-05-u3/stage-results.txt), [legacy checksums before](2026-12-05-u3/legacy-before.txt) and [after U3](2026-12-05-u3/legacy-after-u3.txt).

- The stage test run passed [76/76 Windows](2026-12-05-u3/native-junit.xml) and 76/76 Linux Compose. A fresh five-role Chromium workflow verified the scheduled offering, grade history and private transcript.
- The final regression under U4 additionally verifies the withdrawal-versus-grade write race. The test accepts both valid lock orders and checks the resulting history.

## U4

Run date 2026-12-05. [86/86 Windows](2026-12-05-u4/native-pytest.txt), [Windows JUnit](2026-12-05-u4/native-junit.xml) and [86/86 Linux Compose](2026-12-05-u4/compose-pytest.txt). Both pass all 53 original assignment cases.

- [Fresh five-role Chromium smoke](2026-12-05-u4/compose-smoke.txt) verified the dated offering, second-browser session revocation and the Auditor workflow. [Interactive owner recovery](2026-12-05-u4/recovery.txt) verified the two hidden prompts and invalidation of the old sign-in.
- [Repeated fresh setup](2026-12-05-u4/repeat-setup.txt), [runtime grants and seed counts](2026-12-05-u4/runtime-grants.txt), [typed provisioning events](2026-12-05-u4/provisioning.txt), and [unchanged legacy fixture checksums](2026-12-05-u4/legacy-after-u4.txt).

## U5

Run date 2026-12-05. Local Windows/Docker Desktop staging with PostgreSQL 16.16, Gunicorn 27.0.1, Nginx 1.30.8 and generated loopback TLS.

- [Recovery timings and refusal of a populated target](2026-12-05-u5/recovery-timing.txt), [source snapshot](2026-12-05-u5/source-snapshot.txt), [target snapshot](2026-12-05-u5/restored-snapshot.txt) and [corrupt archive refusal](2026-12-05-u5/checksum-refusal.txt).
- [Topology and TLS package versions](2026-12-05-u5/topology.txt), [HTTPS checks](2026-12-05-u5/restored-https.txt), [runtime grants](2026-12-05-u5/restored-grants.txt), [actual denied audit writes](2026-12-05-u5/runtime-denied-writes.txt), [database outage and recovery](2026-12-05-u5/database-outage.txt), [five-role restored browser smoke](2026-12-05-u5/restored-smoke.txt) and [Django deployment checks](2026-12-05-u5/deploy-check.txt).
- [89/89 Windows](2026-12-05-u5/native-pytest.txt), [Windows JUnit](2026-12-05-u5/native-junit.xml) and [89/89 Linux Compose](2026-12-05-u5/compose-pytest.txt). Both suites retain all 53 original tests.
- [Image and dependency scan scope](2026-12-05-u5/security-scan.md). Archive files, credentials and private keys remain in ignored local storage.

## U6

Run date 2026-12-05. Source changes and evidence are local. The [environment record](2026-12-05-u6/environment.json) identifies the base commit, hardware and measured source hashes.

- [89/89 Windows Edge](2026-12-05-u6/native-pytest.txt), [Windows JUnit](2026-12-05-u6/native-junit.xml), [89/89 Linux Chromium](2026-12-05-u6/compose-pytest.txt) and [five-role HTTPS smoke](2026-12-05-u6/staging-smoke.txt).
- [Initial axe findings](2026-12-05-u6/accessibility-before.json) and [final axe and companion checks](2026-12-05-u6/accessibility-after.json). Screens were reviewed at desktop and mobile widths, with additional 320 px checks. [Student records desktop](2026-12-05-u6/screenshots/students-1440.png), [student records mobile](2026-12-05-u6/screenshots/students-390.png) and [grade validation error mobile](2026-12-05-u6/screenshots/grade-error-390.png).
- [Fixture manifest](2026-12-05-u6/fixture.json), [performance summary](2026-12-05-u6/performance.json), [raw client measurements](2026-12-05-u6/measurements.json), [correlated server events](2026-12-05-u6/server-timings.jsonl) and [eight verified grade-write audit events](2026-12-05-u6/mixed-integrity.json).
- [Small query profile](2026-12-05-u6/queries-small.json), [intermediate query profile](2026-12-05-u6/queries-intermediate.json) and [full query profile](2026-12-05-u6/queries-full.json).

## U7

Run date 2026-12-05. [Clean verification method](2026-12-05-u7/review-method.md) · [Assignment traceability](../../docs/traceability.md) · [Release checklist](../../docs/upgrade/release-checklist.md).

- [First clean run failure](2026-12-05-u7/clean-first-failure.txt) and [focused fresh-role retest](2026-12-05-u7/clean-fixture-retest.txt) retain the original failure and the successful verification after fixing the fixture.
- [Clean demo startup](2026-12-05-u7/clean-demo-start.txt), [89/89 Linux regression from the extracted source](2026-12-05-u7/clean-docker-pytest.txt), [five-role browser acceptance](2026-12-05-u7/clean-browser-smoke.txt), and [clean staging HTTPS verification](2026-12-05-u7/clean-staging-https.txt).
- [89/89 native regression](2026-12-05-u7/native-pytest.txt), [native JUnit](2026-12-05-u7/native-junit.xml), and [rendered overview of all eight report pages](2026-12-05-u7/report-pages.png).

## Release follow-up

[Runtime container counts, staging recovery and scanner verification](2026-12-05-release/verification.md), 2026-12-05. The evidence records the tested database image and links to the baseline and follow-up CI checks.

## V3 R1

[R1 local verification](2026-12-05-v3-r1/verification.md) · [Windows JUnit, 92/92](2026-12-05-v3-r1/native-junit.xml). T04 is verified against the literal scenario. T18 and T19 have additional defensive coverage and are tracked as partial matches. [Entry checkpoint](../../docs/upgrade/v3/checkpoint-assessment.md)

## V3 U8A

[Identity, database upgrade and MFA restore verification](2026-12-05-v3-u8a/verification.md). Both full suites passed 108/108. The restore verified the enrolled authenticator and recovery behavior over HTTPS.

## V3 U8B

[Audit checkpoint, recovery and Auditor workspace evidence](2026-12-05-v3-u8b/verification.md). Both full suites passed 114/114 and the signed checkpoint matched the covered rows after restore.

## V3 U8C

[CSV exchange, runtime browser flow and transaction evidence](2026-12-05-v3-u8c/verification.md). Both full suites passed 129/129 after the action-layout regression was corrected.

## V3 U8D

[Scoped security review, remediation and image/dependency evidence](2026-12-05-v3-u8d/verification.md). Both full suites passed 131/131 and all three inspected staging images passed the critical/high scan.

## V3 E1

[Scoped workflow, accessibility and reviewed captures](2026-12-05-v3-e1/verification.md). The 134-case suites and 50-screen-pair review are recorded with their environment and limits.

## V3 E2

[Operations, workload comparison and SBOM receipts](2026-12-05-v3-e2/verification.md). The 392-request HTTPS workload had no unexpected results, and readiness recovered after a controlled database outage.

## V3 R2

[Clean-source qualification, restore and exact image evidence](2026-12-05-v3-r2/verification.md) · [134-case Windows JUnit](2026-12-05-v3-r2/native-junit.xml) · [tested source manifest](2026-12-05-v3-r2/runtime-sha256.json).

## V3 R3

[Report and technical handoff verification](2026-12-05-v3-r3/verification.md) · [Pages 1–4](2026-12-05-v3-r3/report-pages-1-4.png) · [Pages 5–8](2026-12-05-v3-r3/report-pages-5-8.png).

## V4-00 to V4-10

| Stage | Actual evidence |
|---|---|
| V4-00 | [Revalidated baseline and before screens](2026-12-05-v4-00/verification.md) |
| V4-01 | [Design system and real first slice](2026-12-05-v4-01/verification.md) |
| V4-02 | [Responsive shell, sign-in and keyboard controls](2026-12-05-v4-02/verification.md) |
| V4-03 | [Student workspaces, contact and transcript](2026-12-05-v4-03/verification.md) |
| V4-04 | [Lecturer workflow and stale revision](2026-12-05-v4-04/verification.md) |
| V4-05 | [Registrar record and bounded CSV import](2026-12-05-v4-05/verification.md) |
| V4-06 | [Auditor, Administrator and security](2026-12-05-v4-06/verification.md) |
| V4-07 | [Route inventory, filters and responsive consistency](2026-12-05-v4-07/verification.md) |
| V4-08 | [HTTPS browser, accessibility and performance](2026-12-05-v4-08/verification.md) |
| V4-09 | [Clean qualification, startup, upgrade, recovery and scans](2026-12-05-v4-09/verification.md) · [150-case JUnit](2026-12-05-v4-09/native-junit.xml) · [Exact runtime manifest](2026-12-05-v4-09/runtime-sha256.json) |
| V4-10 | [Report, final review and handoff](2026-12-05-v4-10/verification.md) |
