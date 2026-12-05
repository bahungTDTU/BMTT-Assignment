# C9 independent compliance review

Reviewed 2026-12-05 at HEAD `cecd63b`, including the existing working-tree changes. The review uses the assignment checklist in `docs/plan/remaining-work.md:91–109` and the mandatory-scenario mapping in `docs/traceability.md:24–45`. The original assignment PDF was unavailable in the checkout. Test results below come from the saved final run. This review made no new application or database requests.

## Assignment checklist

| Item | Verdict | Evidence | Note |
|---|---|---|---|
| Submission structure and name | FAIL | `docs/plan/remaining-work.md:93`, `scripts/build_submission.py:31–86,173–187`, direct path inspection | README, report, source, schema, seed data, tests and evidence are present. `submission/team.json` and all three member PDFs are absent. `demo-video-link.txt` contains `PENDING`. The official archive name and contents await a completed package. |
| Report length and required section headings | PASS | Existing `report.pdf`, pp. 1–9, extracted with `pdftotext`. `scripts/build_report.py:36–42`, `docs/report.md:1–207` | Nine body pages. Title and group-information section p. 1, overview p. 2, security architecture p. 3, threat model p. 4, matrix and policy explanation p. 5, implementation and database security p. 6, test plan and results p. 7, operational validation p. 8, and risks, conclusion, individual summaries and references p. 9. |
| Report group information and individual summaries | PENDING-HUMAN | `report.pdf`, pp. 1 and 9. `submission/team.example.json`, `scripts/build_report.py:33–63` | Official identifiers, member details and contribution summaries still show `PENDING`. The team must confirm the template's responsibility labels before rebuilding. |
| Threat model and DFD | PASS | `docs/threat-model.md:3–18`, `docs/diagrams/system-flow.mmd:1–24`, `report.pdf`, pp. 3–4 | Twelve threats have impacts and controls, including all eight named threats. The DFD and report cover the browser, application, database and trusted operator boundaries. Update two stale control descriptions in the standalone document. |
| Access-control matrix and explanation | PASS | `docs/access-control-matrix.md:3–26`, `docs/access-control-policy.md:3–9`, `report.pdf`, p. 5. `source/urs/policy.py:25–66`, `source/urs/http.py:132–181` | The matrix lists roles, resources, actions, conditions and denials. The report explanation fits on one page. Together with the policy document it covers default deny, least privilege, separation of duties, role conflicts, one active role, ownership and teaching assignment. |
| Required audit events and fields | PASS | Code and test mapping in **Audit events** below. | Every required event has an emission path. Required metadata is stored as structured fields. |
| Test minimums, mandatory scenarios and original additions | PASS | **Test coverage** below. `evidence/final/2026-12-05/junit.xml`, `evidence/final/2026-12-05/compose-pytest.txt:183` | Saved JUnit reports 158 cases, zero failures, errors or skips and all 57 numbered IDs. T18 and T19 have literal scenario evidence through T54–T57. |
| Per-test plan, results and traceability | PASS | `docs/test-plan.md:5–65`, `docs/test-results.md:5–63`, `docs/traceability.md:24–57` | The tables give IDs, preconditions, roles, actions, expected and actual outcomes, verdicts and evidence links. `E3-ASG-04` supplements T04. The T18 and T19 results link the original cases to their literal counterparts. |
| Remaining risks | PASS | `docs/security-review.md:3–12`, `docs/report.md:182–192` | Six risks in the standalone review and five in the report. Each includes the limitation, likelihood, impact, rating, mitigation and implementation status. |
| Screenshot evidence | PASS | `evidence/evidence-index.md:27–33`. Visually inspected `evidence/screenshots/{accounts-and-roles,T10-lecturer-grade-updated,T17-administrator-denied,T05-password-hashes-redacted,audit-success-and-denial,test-suite-results}.png`. | All six requested categories are visible. The hash screenshot shows Argon2id with digests redacted. The test screenshot is from the 53-case baseline. The final 158-case result is in the saved console and JUnit. |
| Video length and content | PENDING-HUMAN | `docs/demo-script.md:7–21,25–33`, `demo-video-link.txt:1` | The 7:30 script includes the group and system introduction, authentication, one allowed action, three denials, input testing, audit review and all three speakers. The recording, actual duration, contributions and viewer access remain unverified. |

## Code and release checks

| Item | Verdict | Evidence | Note |
|---|---|---|---|
| Route coverage by `@protected` or listed public exception | FAIL | `source/config/urls.py:19–75`, decorator inventory below | 45 of 50 declared routes use `@protected`. Four are intentional pre-authentication routes. Logout is the fifth exception, outside the brief's public list, and performs its own account-state check. |
| Academic reads through policy-scoped querysets | FAIL | `source/urs/views.py:598–611`, `source/urs/forms.py:91–94`, `source/urs/policy.py:25–66`, query review below | The Registrar enrollment-create form renders Django's default Student choices without calling `policy.students`. Only the Registrar can reach the form and the Registrar policy grants all students. The review found no academic record returned outside that role's authorized scope. |
| SQL construction from request data | PASS | Search for `cursor.execute`, `.raw(`, `.extra(`, `RawSQL` and SQL-like f-strings in `source/`. `source/urs/health.py:13–22`, `source/urs/audit_checkpoint.py:37–42`, `source/urs/management/commands/setup_urs.py:13–35,55–84`. T54–T55. | No request-derived formatted SQL found. Probes and owner checks use fixed statements. Trusted setup uses bound values, psycopg SQL composition and checked-in scripts. No `.raw(`, `.extra(` or `RawSQL` usage found. |
| Template escaping and HTML formatting | PASS | Searches for the `safe` filter, `mark_safe`, `autoescape off` and `format_html`. `source/urs/views.py:308,524,695–696,776–780`. T56–T57. | No template escape bypass found. All five `format_html` calls use literal format strings and pass values as arguments. |
| Runtime audit grants | PASS | `database/permissions.sql:2–5,22,32–34`, `source/urs/management/commands/setup_urs.py:16–36`, `tests/test_database.py:34`, `evidence/test-results/runtime-grants.txt:2–6`. T22. | Table privileges are revoked before granting audit SELECT and INSERT. Sequence USAGE supports inserts. Saved PostgreSQL evidence records UPDATE, DELETE and TRUNCATE as false. |
| Strict report check command | FAIL | Command output below. `report.pdf`, pp. 1 and 9. | The launcher exited 101 before the script ran. Independent PDF inspection confirms length and headings. Visible team placeholders still block report readiness. |
| Submission preflight command | FAIL | Command output below. Direct path inspection and `scripts/build_submission.py:37–102,137–165`. | The launcher exited 101 before the script ran. The missing team file, member PDFs and completed video link are independently confirmed. |
| Git contribution attribution | PENDING-HUMAN | `git --no-optional-locks shortlog -sn HEAD` and `git --no-optional-locks log --format='%h %an' HEAD`. `docs/plan/remaining-work.md:22,47`. | 12 commits total. `Bahung` authored 9 and `bahungTDTU` authored 3. The plan attributes all 12 to one person. The two labels alone cannot verify whether they belong to one person. Flagged as a single-contributor risk because history does not substantiate contributions from all three members. |

### Route exceptions

| Route | Evidence | Control |
|---|---|---|
| `/health/live/` | `source/config/urls.py:20`, `source/urs/health.py:7–10` | Public GET/HEAD. Fixed liveness response. |
| `/health/ready/` | `source/config/urls.py:21`, `source/urs/health.py:13–22` | Public GET/HEAD. Database probe returns status only. |
| `/login/` | `source/config/urls.py:23`, `source/urs/views.py:29–65` | Public GET/POST. Authentication is throttled. |
| `/login/verify/` | `source/config/urls.py:24`, `source/urs/identity_views.py:32–57` | Pre-authentication GET/POST requires a valid session-bound login challenge to proceed. |
| `/logout/` | `source/config/urls.py:25`, `source/urs/views.py:68–77`, `source/urs/http.py:132–161`, `source/config/settings.py:19`. T04, T38. | CSRF-protected POST. The view checks account and session state inside a transaction. Only a valid session reaches the logout audit and tracked-session removal. The decorator is absent. |

The four Django error handlers at `source/config/urls.py:72–75` render errors. They are outside the count of 50 `path()` declarations.

### Academic query coverage

| Response path | Evidence | Scope |
|---|---|---|
| Dashboard | `source/urs/views.py:170–211`, `source/urs/workspaces.py:136–157` | Role-checked aggregates over scoped enrollments, courses and students. Registrar import preview lookup is per user. |
| Student profile, contact, enrollments, grade detail and transcript | `source/urs/views.py:271–370` | Student follows the stored account relation. Enrollment and transcript joins start from policy enrollments. An explicit student ID is resolved through the permitted students. |
| Lecturer courses, roster and grades | `source/urs/views.py:373–515` | Assigned courses and enrollments are selected through policy. Grade edit and creation resolve the active permitted enrollment before the direct grade lookup at line 444. History uses a previously scoped grade. |
| Registrar records, grades and enrollment list/editor | `source/urs/views.py:518–595,614–653`, `source/urs/forms.py:77–88` | Student and enrollment reads use policy scoping. Student creation presents eligible user accounts with Student membership and no linked profile. Registrar's all-record scope is explicit in policy. |
| Registrar enrollment creation | `source/urs/views.py:598–611`, `source/urs/forms.py:91–94`, `source/urs/models.py:54–67` | The Student model choice uses Django's implicit queryset. The Registrar's action check supplies the role boundary. Set the choice queryset through policy for literal compliance. |
| CSV exports, import and preview | `source/urs/exchange_views.py:42–141`, `source/urs/exchange.py:83–100` | Exports use policy students, courses or enrollments. Import uses policy students and limits duplicate checking to their resolved IDs and selected course IDs. The preview is user-owned and expires. Confirmation revalidates the rows. |

### Audit events

| Required event | Emission evidence |
|---|---|
| Login success and failure | `source/urs/identity_views.py:20–29,44–57`, `source/urs/views.py:37–44,60–65`. T01–T03, T54. |
| Logout | `source/urs/views.py:68–77`. T04, T31. |
| Create or disable user | `source/urs/views.py:796–805,829–840`. T26, T31. |
| Assign or remove role | `source/urs/views.py:851–869`. T16, T24, T31. |
| Create or update grade | `source/urs/views.py:459–473`. T10, T35. |
| Denied grade modification | `source/urs/views.py:445–449,476–496`, `source/urs/http.py:107–115,187–195`. T08, T11, T13, T20, T25. |
| Denied access to another record | `source/urs/views.py:315–322,388–391,500–503`, `source/urs/http.py:187–204`. T07, T09, T37. |

`source/urs/models.py:243–260` defines timestamp, actor, event, target type and optional ID, result, role, reason and correlation ID. `source/urs/http.py:125–129` records those fields. Anonymous failures have no authenticated actor. Required event paths pass controlled reason codes or no reason and store IDs and event metadata. T34 checks that password and session values are absent.

### Test coverage

Mandatory IDs recorded in the saved JUnit are **T01, T02, T03, T04, T05, T06, T07, T08, T09, T10, T11, T12, T13, T14, T15, T16, T17, T18, T19, T20**. See `tests/test_security.py:29–188` and `tests/test_browser.py:12`. The saved console also confirms T04's session-reuse supplement at `evidence/final/2026-12-05/compose-pytest.txt:107` and `tests/test_v3_assignment.py:15`.

| Category | Minimum | Verified examples from saved run |
|---|---:|---|
| Total | 20 | 57 numbered IDs in 158 test cases |
| Authentication | 5 | T01, T02, T03, T04, T05 |
| Authorization | 10 | T06, T07, T08, T09, T10, T11, T12, T13, T14, T15, T16, T17 |
| Injection or input validation | 3 | T21, T29, T51, T54, T55, T56, T57 |
| Audit | 2 | T20, T31, T34 |
| Original additions | 5 | T21, T22, T23, T24, T25 among T21–T57 |

`tests/test_assignment_literal.py:33,77,122,190` implements the literal T18 login and search cases (T54–T55), and the literal T19 stored-script browser and server cases (T56–T57). The final console records all eight executions of these four IDs passing at lines 23–27 and 153–155. The initial run recorded one T44 failure at a quota window boundary, followed by a 158/158 rerun. See `evidence/final/2026-12-05/verification.md:9–29`.

### Command results

The session exposes workspace-write. This review used read operations until writing this document. The report command uses the script's `--no-write` flag because `--check` alone writes the PDF and DFD. `-B` disables Python bytecode writes.

```text
.\.venv\Scripts\python.exe -B scripts/build_report.py --check --no-write
Unable to create process using '"C:\BMTT_ASSIGNMENT\.venv\Scripts\python.exe" -B scripts/build_report.py --check --no-write': Access is denied.
EXIT=101

.\.venv\Scripts\python.exe -B scripts/build_submission.py --preflight-only
Unable to create process using '"C:\BMTT_ASSIGNMENT\.venv\Scripts\python.exe" -B scripts/build_submission.py --preflight-only': Access is denied.
EXIT=101

.\.venv\Scripts\python.exe -V
Unable to create process using '"C:\BMTT_ASSIGNMENT\.venv\Scripts\python.exe" -V': Access is denied.
EXIT=101
```

- **PASS** `pdftotext.exe -layout -enc UTF-8 report.pdf -` exited 0 and returned nine nonempty pages with the headings listed in the checklist.
- **PASS** PowerShell XML inspection of `evidence/final/2026-12-05/junit.xml` returned 158 cases, zero failures, zero errors, zero skips, and 57 distinct numbered IDs with none missing.
- **PASS** `git --no-optional-locks shortlog -sn HEAD` returned 9 for `Bahung` and 3 for `bahungTDTU`.
- **NOT RUN** Contribution build, release archive build and Docker tests. The saved Compose and Chromium artifacts provide test evidence.
- **PASS** The before-and-after `git --no-optional-locks status --porcelain=v1 -uall` comparison added only `?? docs/plan/review-report.md`. All 67 pre-existing status entries remained. The combined SHA-256 over the other 444 tracked and unignored file paths and their hashes was identical before and after (`6B010F0C5C663EC7846AE3815293C89E1E414B3D9E59E6F6B3D1E37A032F139F`).

## Open items

1. **Human-only** Complete `submission/team.json` and all three individual statements with verified identifiers, contributions, hours, responsibility labels and peer assessments. Confirm which authors represent each member and have members record their own genuine work under their own identities.
2. **Human-only** Record the three-member demo, confirm playback and a duration of at most 8:00, and replace the video link's `PENDING` value.
3. **Codex-fixable** Once the official inputs and a working virtual environment are available, build the three contribution PDFs and final report, rerun the read-only checks, verify the report length and the official archive's name and contents. **Human-only** All three members review the final submission and one member submits it.
4. **Codex-fixable** Apply the central policy to the enrollment form's Student choices and bring logout under the required decorator or explicitly approve its existing guarded exception. Preserve CSRF, session invalidation, account locking and logout audit behavior.
5. **Codex-fixable** Synchronize the threat model's MFA and JavaScript descriptions with the implemented optional TOTP and `urs.js` (`docs/threat-model.md:7,11`, `source/urs/identity_views.py:108–163`, `source/templates/base.html:9`). Add a final-run result screenshot if the group wants the screenshot itself to show the 158-case run.
