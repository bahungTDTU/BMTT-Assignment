# University Records System
## Design, Implement, and Audit Secure Access Control

Information Security Group Assignment | Faculty of Information Technology | Academic year 2026-2027

Group submission identifiers and the names of Students A, B and C await team confirmation. Report and local review date: 5 December 2026.

## System overview

URS records university accounts, student profiles, courses, enrollments, marks and security audit events. Students see their own records. Lecturers manage marks for their assigned classes. Registrars maintain profiles and enrollments and read marks. Security Auditors inspect event metadata and access policies. System Administrators maintain accounts and memberships.

The implementation uses Python 3.12, Django 5.2, PostgreSQL 16, server-rendered templates and Docker Compose. The stack remains provisional pending instructor approval. All recorded verification uses synthetic records and local services.

## Objectives and scope

- Enforce default-deny authorization with one active role and explicit record scope.
- Preserve grade and enrollment history while handling conflicting writes.
- Make security events reviewable without revealing credentials or academic values.
- Provide repeatable tests, sanitized evidence and a verified recovery procedure.

The academic upgrade adds dated offerings, grade revisions and private transcripts. The security upgrade adds bounded sessions, session revocation, trusted recovery and filtered audit history. A separate HTTPS profile supports local operating and performance checks.

## Evidence status

The final U6 regressions passed 89/89 on each of Windows/Edge and Docker/Chromium. The suite retains all 53 original test IDs. The test section identifies where original requests were covered by a narrower verification method. The package checklist tracks the instructor approval, official identifiers, contribution PDFs and video that remain open.

---

# Security architecture

Staging places the browser, the local application services and PostgreSQL on distinct trust boundaries. The browser sends credentials and form values over loopback HTTPS. Nginx terminates TLS and forwards requests to Gunicorn through a shared Unix socket. Django validates sessions, CSRF, current roles and record scope before processing protected operations.

[[dfd]]

Figure 1. Local staging data flows. The assignment demo has a separate loopback HTTP entry point. PostgreSQL has no published staging port. Setup reaches PostgreSQL under the trusted owner identity.

## Data model and ownership

An account may have one student profile and several memberships. An offering links to a catalog entry and term, and an assignment links an offering to a lecturer. An enrollment connects a student with an offering and may have one current grade. Grade revisions preserve earlier values in academic scope. Audit rows store typed events and opaque targets. The Auditor receives metadata in the audit and policy views.

## Deployment and trust decisions

A modular monolith keeps role checks, writes and audit events in the same application transaction boundary. The web process connects as urs_app, and the separate setup process uses urs_owner. The staging profile runs non-root services and isolates the private data network. The runbook documents trusted setup, TLS, backup, restore and credential rotation.

---

# Threat model

Assets include credentials, sessions, role membership, academic records, security events, backup archives and database credentials. Actors include visitors, the five application roles, compromised accounts, trusted operators and infrastructure owners. Figure 1 shows the browser, application, database and operator boundaries.

| Threat | Potential impact | Implemented control | Verification |
|---|---|---|---|
| Account compromise | Access within the victim's role | Argon2id, generic failures, quotas, session bounds and revocation | T02-T05, T26, T44-T50, U4 |
| Privilege escalation | Unauthorized record or role changes | Explicit permissions, one active role, account recheck and limited write fields | T08, T13-T17, T23-T27, T50 |
| Direct object access | Exposure of a student's data or roster | Ownership and teaching predicates in lookups | T06-T11, T37, T51 |
| Unsafe query construction | Database disclosure or changes | Django ORM, bound SQL and restricted grants | T18 literal-input variant, T22, T33, T51 |
| Script injection in stored text | Browser execution and session exposure | Template escaping and restrictive content policy | T19 benign-markup variant, browser checks |
| Unauthorized or stale grade edit | Loss of grading integrity | Assigned active enrollment, row lock, revision check and range constraint | T10-T11, T13, T21, T28, U3 race checks |
| Audit tampering | Loss of evidence | Runtime append privileges and read-only Auditor | T22, T36, T39, U5 denied writes |
| Credential or record leakage | Exposure through logs and responses | Typed metadata, generic errors, no-store and generated credentials | T30, T32, T34, U4 and U5 |
| Cross-site request forgery | Unwanted authenticated action | CSRF validation and POST for sensitive operations | T25 and U4 session checks |
| Recovery or grant drift | Missing data or elevated runtime rights | Checksum, empty-target restore, data comparison and setup grants | U3/U4 migration and U5 restore |

The detailed threat model and release checklist identify residual risks that require deployment or operator decisions.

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
| Private transcript | Own | Deny | All | Deny | Deny |
| Audit events and access policy | Deny | Deny | Deny | Read only | Deny |
| Accounts, status and roles | Deny | Deny | Deny | Deny | List all; manage others |
| Delete records or edit catalog, policy or audit over the web | Deny | Deny | Deny | Deny | Deny |

## Policy explanation

Default denial comes from the action-to-role policy. Record selectors apply least privilege to each lookup. Registrars maintain enrollments with grade-read access. Administrators manage other accounts and gain academic permissions only by selecting a separately assigned role.

One session uses one active role. Membership, account and session state are checked on protected requests. Ownership uses the linked profile account. Teaching scope follows the offering assignment. The grade transaction rechecks enrollment status and the submitted revision. Scope misses return 404 and disallowed roles receive 403. Common account settings apply to the current user.

---

# Security implementation

## Accounts and sessions

Django uses Argon2id as its primary password hasher. Incorrect, disabled and unknown logins receive the same general failure. The local five-minute quota allows eight attempts per source and username and 48 per source. Successful login rotates the session key. Sessions expire after 30 minutes of recorded inactivity or eight hours from sign-in. Logout removes the server session.

Password changes keep the current browser and invalidate other sessions. Account disabling invalidates existing sessions, including after re-enabling. Users can revoke other sessions from their account. An interactive owner command resets an enabled account's password and revokes all sessions.

## Validation and database privileges

Forms allow explicit fields and validate range, precision and type. Django ORM and bound SQL handle database values. Template encoding keeps stored text inert. HTTP mutations require CSRF protection, and safe error pages omit internal details.

| Identity or resource | Effective scope |
|---|---|
| urs_owner | Trusted migrations, role provisioning, catalog maintenance and account recovery |
| urs_app | Connection and schema usage plus scoped table, column and sequence privileges |
| Audit and grade revisions | Runtime SELECT and INSERT; no runtime UPDATE or DELETE |
| Academic integrity | Unique student/offering enrollments and revision numbers; marks from 0.00 to 10.00 |

Grade writes lock the enrollment. A stale version returns 409. Withdrawal retains the enrollment and mark and prevents further grade changes while withdrawn. Transaction tests verify grade rollback when required audit insertion fails.

## Audit events

The log includes sign-in success/failure and logout, account creation and disabling, role assignment and removal, grade creation and changes, denied grade writes and out-of-scope record access. Events carry time, actor when known, type, target, result and safe reason metadata. HTTP events have a server-generated request ID. Success events commit with protected changes. Denial events are recorded after the rejected transaction ends.

---

# Test plan and results

[[results]]

Linux with Chromium also passed 89/89. Pytest runs on disposable PostgreSQL. Integration tests verify scope and CSRF, while a dedicated runtime connection checks database privileges. The five-role browser workflow runs against the normal web service.

| Assignment case range | Verified behavior and scope |
|---|---|
| T01-T05 | Valid, incorrect and disabled logins, logout and password storage. T04 verifies session-row deletion and a denied protected request after logout. |
| T06-T13 | Student self-access and denial; Lecturer assigned roster and grade changes; denied writes preserve grades; Registrar enrollment and grade-write denial. |
| T14-T17 | Auditor read-only scope, Administrator role assignment and Administrator grade-access denial. |
| T18-T19 | Defensive variants cover bound literal login input and harmless markup encoded as text. |
| T20 | A denied privileged operation appears in the security log with a controlled reason. |

## Scope of mandatory scenarios

T04 does not resubmit a previous session identifier. T18 does not use the assignment's active injection input. T19 uses benign markup instead of executable stored content. These cases are partial matches to the original scenarios although their implemented tests pass.

T21-T53 are 33 original additional cases covering grade and field validation, safe filters, database constraints and audit isolation, account lifecycle and rollback. The category table in docs/traceability.md maps the five authentication, ten authorization, three injection or validation and two audit-log minimums separately from the three partially matched scenarios.

The test plan specifies role, setup, action, expected and actual behavior. The evidence indexes connect case IDs to source, JUnit and screenshots of created users, allowed and denied actions, masked hash evidence and audit entries.

---

# Operational validation

## Setup, migration and recovery

U3 and U4 migrated an isolated baseline fixture. All eight group digests matched across the migration and repeated setup. Historical records retained IDs, grades, enrollment and audit data. Baseline revisions represent the last known marks.

U5 used an independent PostgreSQL source and empty destination. The 70,494-byte backup took 0.45 seconds. Restore and database startup took 4.53 seconds. HTTPS login and protected routes were verified in 16.06 seconds from destination startup. All 13 persistent table digests matched. Trusted setup recreated runtime access. The tool refused an invalid checksum and an occupied destination.

The release follow-up verified that the staging image omits the old layer containing gosu. All 13 restored table digests matched after restarting with the rebuilt image. HTTPS Student sign-in succeeded, and Docker Scout found zero critical or high findings on the inspected database image.

## Staging workload and accessibility

| Verification | Actual U6 result |
|---|---|
| Fixture and load | 1,000 synthetic students, 50 lecturers, 100 offerings, 5,000 enrollments and 15,020 illustrative audit rows; 10 simultaneous actors |
| Warm reads | 240 requests, 90.09 requests/s, Django p95 27.95 ms and client p95 130.84 ms |
| Mixed reads and writes | 88 requests, including eight grade saves with eight matched audit events and the expected revisions |
| Login and errors | Ten-login client p95 808.11 ms; no unexpected responses or HTTP 5xx across 392 requests |
| Accessibility | 40 desktop/mobile pairs with zero axe violations after the target-size fix; 16 companion checks passed |

During a controlled PostgreSQL stop, staging returned HTTP 200 for liveness and HTTP 503 for readiness. Readiness and sign-in recovered after restart. Accessibility checks used browser viewports and selected criteria. The workload was a short same-host measurement.

---

# Remaining risks and conclusion

Ratings estimate likelihood and impact for institutional deployment. Verification used synthetic data on a local environment.

| Remaining limitation | Likelihood / impact / risk | Recommended improvement and status |
|---|---|---|
| Privileged accounts use passwords only | Medium / High / High | Add phishing-resistant MFA. Deferred. |
| Privileged database owners can alter audit records | Low / High / Medium | Use an independent audit sink. Runtime protection verified; external sink pending. |
| Backups are local and manual | Medium / High / High | Schedule encrypted retention and restores. Isolated restore verified; operational controls pending. |
| Login quotas can aggregate proxy traffic | Medium / Medium / Medium | Review gateway quotas and monitoring. Local quotas implemented. |
| Public TLS and operational ownership are open | Medium / High / High | Provision an approved domain and operational ownership. Loopback TLS verified. |

## Conclusion and individual contributions

The local review demonstrates scoped roles, controlled grade history, append-only runtime auditing and verified recovery. Instructor approval, official identifiers, contribution PDFs and the video are still required for submission.

The assignment allocates A to threat modeling and policy, B to implementation and C to database, audit and testing. Actual tasks, hours, decisions, commits and peer contributions await the three members' confirmation.

## References

- Faculty of Information Technology, Information Security Group Assignment, 2026-2027, pp. 1-8.
- Django 5.2 deployment checklist. https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/
- PostgreSQL 16 privileges. https://www.postgresql.org/docs/16/ddl-priv.html
- W3C Web Content Accessibility Guidelines (WCAG) 2.2. https://www.w3.org/TR/WCAG22/
