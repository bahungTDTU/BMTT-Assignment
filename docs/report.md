# University Records System
## Design, Implement, and Audit Secure Access Control

Information Security Group Assignment | Faculty of Information Technology | Academic year 2026-2027

Group submission identifiers and the names of Students A, B and C await team confirmation. Report and local review date: 5 December 2026.

## System overview

URS records university accounts, student profiles, courses, enrollments, marks and security audit events. Students see their own records. Lecturers manage marks for their assigned classes. Registrars maintain profiles and enrollments and read marks. Security Auditors inspect event metadata and access policies. System Administrators maintain accounts and memberships.

The implementation uses Python 3.12, Django 5.2, PostgreSQL 16, server-rendered templates and Docker Compose. The project owner confirmed the existing stack for the continuation. Verification uses synthetic records.

## Objectives and scope

- Enforce default-deny authorization with one active role and explicit record scope.
- Preserve grade and enrollment history while handling conflicting writes.
- Make security events reviewable without revealing credentials or academic values.
- Provide repeatable tests, sanitized evidence and a verified recovery procedure.

Dated offerings, grade revisions and private transcripts support the academic workflow. V3 adds optional authenticator sign-in, session inventory, independent audit checkpoints and controlled enrollment CSV exchange. A separate HTTPS profile supports local operating and performance checks.

Enterprise 4.0 gives the five roles a consistent navigation, form and table system. The design adds scoped worklist links, a visible stale-grade recovery path, clear CSV preview and discard actions, and responsive views for academic and security work.

Django renders role-scoped HTML. Local CSS and JavaScript handle layout, focus and native control interactions. The browser uses no third-party UI service or client-side store for protected data.

## Evidence status

The V4 clean extraction passed 150/150 on Windows/Edge and Docker/Chromium, retaining all 134 V3 cases, the original 89-case baseline and T01-T53. T04 matches the assignment. The project owner accepted the defensive T18/T19 checks for progression and the literal scenarios remain partial. The official IDs, contributions and video await team input.

---

# Security architecture

Staging places the browser, the local application services and PostgreSQL on distinct trust boundaries. The browser sends credentials and form values over loopback HTTPS. Nginx terminates TLS and forwards requests to Gunicorn through a shared Unix socket. Django validates sessions, CSRF, current roles and record scope before processing protected operations.

[[dfd]]

Figure 1. Local staging data flows. The assignment demo has a separate loopback HTTP entry point. PostgreSQL has no published staging port. Setup reaches PostgreSQL under the trusted owner identity.

## Data model and ownership

An account may have one student profile and several memberships. An offering links to a catalog entry and term, and an assignment links an offering to a lecturer. An enrollment connects a student with an offering and may have one current grade. Grade revisions preserve earlier values in academic scope. Audit rows store typed events and opaque targets. The Auditor receives metadata in the audit and policy views. Account-linked records track sessions, encrypted authenticators, recovery verifiers and expiring identity challenges. Each Registrar may hold one expiring enrollment preview.

## Deployment and trust decisions

A modular monolith keeps role checks, writes and audit events in the same application transaction boundary. The web process connects as urs_app, and the separate setup process uses urs_owner. The staging profile runs non-root services and isolates the private data network. The runbook covers TLS, restore and credential rotation. Operators retain MFA keys separately from backups and verify audit checkpoints using an independent public key and checkpoint receipt.

---

# Threat model

Assets include credentials, sessions, factor keys, role membership, academic records, security events, checkpoints and backups. Actors include visitors, the five application roles, compromised accounts, trusted operators and infrastructure owners. Figure 1 shows the browser, application, database and operator boundaries.

| Threat | Potential impact | Implemented control | Verification |
|---|---|---|---|
| Account compromise | Access within the victim's role | Argon2id, quotas, bounded sessions, revocation and optional TOTP | T02-T05, T26, U8A |
| Privilege escalation | Unauthorized record or role changes | Explicit permissions, one active role, account recheck and limited write fields | T08, T13-T17, T23-T27, T50 |
| Direct object access | Exposure of a student's data or roster | Ownership and teaching predicates in lookups | T06-T11, T37, T51 |
| Unsafe query construction | Database disclosure or changes | Django ORM, bound SQL and restricted grants | T18 defensive check, T22, T33, T51 |
| Script injection in stored text | Browser execution and session exposure | Template escaping and restrictive content policy | T19 defensive check, browser checks |
| Unauthorized or stale grade edit | Loss of grading integrity | Assigned active enrollment, row lock, revision check and range constraint | T10-T11, T13, T21, T28, U3 race checks |
| Audit tampering | Loss of evidence | Append-only runtime grants, read-only Auditor and signed checkpoints | T22, T36, U8B, R2 |
| Credential or record leakage | Exposure through logs and responses | Typed metadata, generic errors, no-store and generated credentials | T30, T32, T34, U4 and U5 |
| Cross-site request forgery | Unwanted authenticated action | CSRF validation and POST for sensitive operations | T25 and U4 session checks |
| Recovery or grant drift | Missing data or elevated runtime rights | Checksum, empty-volume restore, data fingerprints and grants | U5, U8A, R2 |
| Factor replay | Unauthorized session | Time-step high-water mark and atomic single-use recovery codes | U8A, R2 |
| Untrusted CSV and stale import | Spreadsheet or academic-record risk | Formula-shaped cell prefix, bounded input, owner-scoped preview and atomic commit | U8C, U8D, R2 |

---

# Access-control matrix

Own uses the stored account-to-profile relation. Assigned requires current teaching assignment. A grade write also needs an active enrollment. Deny means the current role lacks permission.

| Resource or operation | Student | Lecturer | Registrar | Security Auditor | System Administrator |
|---|---|---|---|---|---|
| Student profile | Own | Deny | All | Deny | Deny |
| Enrollment and course information | Own | Assigned | All | Deny | Deny |
| Roster | Deny | Assigned | Deny | Deny | Deny |
| Update contact information | Own | Deny | Via record edit | Deny | Deny |
| Create or edit student record | Deny | Deny | Eligible create; edit records | Deny | Deny |
| Create or change enrollment | Deny | Deny | All | Deny | Deny |
| Read current grades or revisions | Own | Assigned | All | Deny | Deny |
| Create or update a grade | Deny | Assigned and active | Deny | Deny | Deny |
| Private transcript view | Own | Deny | All | Deny | Deny |
| Transcript or roster CSV | Own transcript | Assigned roster | Deny | Deny | Deny |
| Enrollment CSV preview, discard and commit | Deny | Deny | Own preview and create only | Deny | Deny |
| Audit events, indicators and policy | Deny | Deny | Deny | Read only | Deny |
| Accounts, status and roles | Deny | Deny | Deny | Deny | List all; manage others |
| Delete records or edit catalog, policy or audit over the web | Deny | Deny | Deny | Deny | Deny |

## Policy explanation

Default denial comes from the action-to-role policy. Scoped lookups enforce least privilege. Registrar manages enrollments with grade-read access. Administrator access extends to academic records only through a separately selected, assigned role.

A session has one active role. Protected requests recheck membership, account and session. Grade writes also recheck enrollment status and revision. Out-of-scope lookups return 404 and disallowed roles receive 403. Common account settings apply to the current user.

---

# Security implementation

## Accounts and sessions

Django uses Argon2id as its primary password hasher. Incorrect, disabled and unknown logins receive the same general failure. The local five-minute quota allows eight attempts per source and username and 48 per source. Successful login rotates the session key. Sessions expire after 30 minutes of recorded inactivity or eight hours from sign-in. Logout removes the server session.

Password changes keep the current browser and invalidate other sessions. Account disabling invalidates existing sessions, including after re-enabling. Users can revoke one or all other sessions. A trusted owner can reset an enabled account's password and revoke all sessions. Enrolled accounts complete a pending TOTP or recovery challenge before session creation. Secrets use Fernet encryption, recovery verifiers use Argon2 and each recovery code is consumed once. Sensitive actions require recent verification bound to the active role.

## Validation and database privileges

Forms allow explicit fields and validate range, precision and type. Django ORM and bound SQL handle database values. Template encoding keeps stored text inert. HTTP mutations require CSRF protection, and safe error pages omit internal details.

| Identity or resource | Effective scope |
|---|---|
| urs_owner | Trusted migrations, role provisioning, catalog maintenance and account recovery |
| urs_app | Connection and schema usage plus scoped table, column and sequence privileges |
| Audit and grade revisions | Runtime SELECT and INSERT; no runtime UPDATE or DELETE |
| Academic integrity | Unique student/offering enrollments and revision numbers; marks from 0.00 to 10.00 |

Grade writes and withdrawals lock the enrollment. A stale grade returns 409 and offers a link to reread the authorized current revision. Withdrawal retains grades. The Registrar's 50-row preview expires after ten minutes. The owner can discard it. Confirmation rechecks scope and references. Exports stop at 500 rows or 256 KiB. Protected changes roll back if required audit insertion fails.

## Audit events

The log includes sign-in success/failure and logout, account creation and disabling, role assignment and removal, grade creation and changes, denied grade writes and out-of-scope record access. Events carry time, actor when known, type, target, result and safe reason metadata. HTTP events have a server-generated request ID. Success events commit with protected changes. Denied writes are recorded after rollback. Independently signed Ed25519 checkpoints cover selected audit rows. Verification identifies changed, missing and later uncheckpointed rows. Recorder metadata excludes factor codes and CSV contents.

---

# Test plan and results

[[results]]

Docker/Chromium also passed 150/150 with zero skips. Both runs used disposable PostgreSQL and freshly extracted source. Integration tests verify scope, CSRF, MFA, CSV, transaction and checkpoint behavior. Five-role browser workflows passed on the demo and restored HTTPS.

| Assignment case range | Verified behavior and scope |
|---|---|
| T01-T05 | Valid, incorrect and disabled logins, logout and password storage. The R1 T04 check verifies session-row deletion and rejections when the former session is presented. |
| T06-T13 | Student self-access and denial; Lecturer assigned roster and grade changes; denied writes preserve grades; Registrar enrollment and grade-write denial. |
| T14-T17 | Auditor read-only scope, Administrator role assignment and Administrator grade-access denial. |
| T18-T19 | Defensive variants verify PostgreSQL parameter binding and inert text encoded in the profile and edit forms. |
| T20 | A denied privileged operation appears in the security log with a controlled reason. |

## Scope of mandatory scenarios

T04 confirms an already invalidated synthetic session cannot read or write the profile. A new login succeeds and the prior session remains invalid. The project owner accepted the defensive checks for T18 and T19 to continue engineering. The literal assignment scenarios remain unverified.

T21-T53 are 33 original additional cases covering grade and field validation, safe filters, database constraints and audit isolation, account lifecycle and rollback. The category table in docs/traceability.md maps the five authentication, ten authorization, three injection or validation and two audit-log minimums separately from the partial scenarios.

The test plan specifies role, setup, action, expected and actual behavior. The evidence index maps case IDs to source, the V4 JUnit and scoped browser results. Historical masked hash evidence and audit entries are retained.

---

# Operational validation

## Setup, migration and recovery

The V4 clean extraction ran two demo services and three HTTPS staging services. All 15 persistent fingerprints matched when a synthetic V3 database was started with V4 and again after reopening the project. Restore rejected an occupied destination and an invalid checksum.

A current 81,433-byte archive restored with all 15 persistent fingerprints intact. Restored HTTPS accepted TOTP and an unused recovery code and rejected the consumed code. The independent checkpoint found 2 intact, 0 changed, 0 missing and 9 later uncheckpointed rows. Trusted setup reinstated the restricted runtime grants.

The extracted Linux/amd64 staging images had zero critical or high Docker Scout findings. The Python dependency audit reported no known vulnerabilities. Hosted CI for this working-tree candidate remains pending.

## Staging workload and accessibility

| Verification | Actual V4 result |
|---|---|
| Fixture and load | Original V3 full fixture plus the synthetic seed. Ten concurrent actors ran three trials of 392 requests, with 240 warm reads per trial. |
| Warm reads | Median trial p95 was 34.93 ms in Django and 150.03 ms at the client. V3 measured 35.62 ms and 149.57 ms respectively. |
| Writes and errors | All 24 grade saves matched audit events and expected revisions. Zero unexpected responses, HTTP 5xx or missing timing correlation in measured trials. |
| Accessibility | Edge and axe covered 238 screen/viewport pairs at five widths. Zero axe violations, incomplete checks or whole-page overflow. The 50-pair companion passed all 16 manual and behavioral checks. |

During a controlled PostgreSQL stop, staging returned HTTP 200 for liveness and HTTP 503 for readiness. Readiness and sign-in recovered after restart. Accessibility checks used browser viewports and selected criteria. The workload was a short same-host measurement.

---

# Remaining risks and conclusion

Ratings estimate likelihood and impact for institutional deployment. Verification used synthetic data on a local environment.

| Remaining limitation | Likelihood / impact / risk | Recommended improvement and status |
|---|---|---|
| Optional, phishable MFA | Medium / High / High | Optional TOTP verified. Enforced phishing-resistant MFA remains deployment work. |
| Privileged owners can alter audit rows | Low / High / Medium | Independent signed checkpoints tested. Continuous external audit storage remains open. |
| Backup or MFA key custody failure | Medium / High / High | Key separation and isolated restore tested. Managed retention and custody remain open. |
| Login quotas can aggregate proxy traffic | Medium / Medium / Medium | Review gateway quotas and monitoring. Local quotas implemented. |
| Public TLS and operational ownership are open | Medium / High / High | Provision an approved domain and operational ownership. Loopback TLS verified. |

## Conclusion and individual contributions

The local review demonstrates redesigned university workspaces, scoped authorization, MFA and session control, bounded CSV exchange, signed audit checks and recovery. Literal T18/T19, official identifiers, contribution PDFs and the video remain pending. Institutional operation and screen-reader or physical-device assessment require separate verification.

The assignment allocates A to threat modeling and policy, B to implementation and C to database, audit and testing. Actual tasks, hours, decisions, commits and peer contributions await the three members' confirmation.

## References

- Faculty of Information Technology, Information Security Group Assignment, 2026-2027, pp. 1-8.
- Django 5.2 deployment checklist. https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/
- PostgreSQL 16 privileges. https://www.postgresql.org/docs/16/ddl-priv.html
- W3C Web Content Accessibility Guidelines (WCAG) 2.2. https://www.w3.org/TR/WCAG22/
