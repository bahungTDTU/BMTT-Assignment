# University Records System

## Design, Implement, and Audit Secure Access Control

Faculty of Information Technology · Group assignment · Academic year 2026–2027

| Submission information | Current entry |
|---|---|
| Class ID / group ID | Pending team confirmation |
| Student names and IDs | Pending team confirmation |
| Development repository | bahungTDTU/BMTT-Assignment |
| Stack approval | Django and PostgreSQL selected provisionally. Instructor approval pending. |

## System overview

The University Records System stores account identities, student profiles, course assignments, enrollments, grades and security events. Students see their own records. Lecturers begin from assigned course rosters. Registrars manage student records and enrollments. Security Auditors inspect audit history and the permission configuration. System Administrators manage accounts and role memberships.

The application uses Python 3.12, Django 5.2 server-rendered pages and PostgreSQL 16. A PostgreSQL principal dedicated to the web process has a narrower set of grants than the trusted setup principal. The demo uses synthetic identities and binds to loopback.

The release also includes searchable worklists, a self-service password change, administrator disable/re-enable, sign-in attempt limits and a trusted tool for maintaining courses and teaching assignments.

## Objectives

- Enforce separation of duties and record-level policy on the server.
- Maintain grade and enrollment integrity through database constraints and transactional writes.
- Record sensitive actions and denied attempts with enough context for security review.
- Provide reproducible verification, source and evidence for the group assessment.

---

# Security architecture

The main trust boundaries are the browser-to-application boundary, the application-to-data boundary and the separation of trusted setup from the web runtime. The browser carries form values and an opaque session cookie. Django validates credentials, CSRF and current role membership before any protected operation uses its data scope.

[[dfd]]

## Data and ownership

One account can have one profile and multiple role-membership rows. A teaching assignment joins a lecturer to a course. An enrollment joins an existing profile with a course and may have one grade. Audit events reference an actor when known, with a target type and numeric identifier plus event, result, reason and UTC time.

The deployment process creates schema and fixtures using the trusted identity. The web process receives runtime credentials only. The trusted catalog command maintains course inventory and teaching assignments. The web connection reads those records and applies them as part of its authorization scope.

---

# Threat model

The assets are passwords and hashes, session identifiers, role and account state, student information, enrollment, grades, audit history and database credentials. Actors include all five application roles, anonymous visitors, compromised user accounts, trusted setup operators and infrastructure administrators.

| Threat and entry point | Potential impact | Implemented control |
|---|---|---|
| Account compromise at sign-in | Stolen credentials permit access in that account's scope | Argon2id, generic errors, bounded sessions, disabled-account checks and fixed-window request limits |
| Privilege escalation via a role or form | Unintended academic or account-management rights | Named permissions, one active role, membership recheck and explicit fields |
| Insecure direct object references | Another student's private records or grades may be exposed | Ownership or teaching-assignment predicates before page output or mutation |
| SQL injection in form or filter values | Unsafely composed queries could disclose or alter records | Django ORM, bound values and separate database grants |
| Cross-site scripting from stored text | Browser execution could compromise an authenticated session | Template auto-escaping, restrictive CSP and no runtime scripts |
| Unauthorized grade update | Loss of academic integrity | Assigned active enrollment, database range constraint and audit transaction |
| Audit-log tampering | Loss of accountability and evidence | Runtime INSERT/SELECT, no audit mutation grants and read-only Auditor UI |
| Credentials or records leaked through responses/logs | Disclosure to unauthorized readers | Scoped responses, external secrets, safe error pages and typed event details |
| Cross-site request forgery | Unwanted action using an authenticated browser | CSRF middleware, POST-only mutation and SameSite cookies |
| Stale access after revocation | Continued access beyond granted authority | Session deletion at logout and current account/role checks |

The full threat table with test mappings appears in `docs/threat-model.md`. The risk review covers privileged maintenance, credential theft, role delegation and deployment.

---

# Access-control matrix

OWN uses the stored account-to-profile relation. ASSIGNED uses the teaching assignment for the enrollment's course. A dash marks a prohibited operation.

| Action | Student | Lecturer | Registrar | Auditor | Administrator |
|---|---|---|---|---|---|
| Read profile | OWN | — | All | — | — |
| Read enrollment / courses | OWN | ASSIGNED | All | — | — |
| Read roster | — | ASSIGNED | — | — | — |
| Update contact | OWN | — | All | — | — |
| Create or edit student record | — | — | All | — | — |
| Manage enrollments | — | — | All | — | — |
| Read grades | OWN | ASSIGNED | All | — | — |
| Write grade | — | ASSIGNED + active | — | — | — |
| Read logs / policy | — | — | — | Read only | — |
| Create, disable, re-enable and manage roles | — | — | — | — | Subject to self-management guard |
| Hard-delete records or edit logs, courses, assignments or policy | — | — | — | — | — |

## Policy explanation

**Default deny and least privilege.** Every protected request checks an explicitly named action against the current role. Queries apply record scope. The runtime database identity receives grants needed by the application, and the auditor configuration is read-only.

**Separation, conflicts and multiple roles.** An enabled account can hold several memberships but selects one active role. The Registrar role is denied grade writes. The Administrator role has no academic permissions. A dual Administrator/Lecturer can grade only after choosing Lecturer and only within its course scope. The administrator cannot self-disable or change its own roles.

**Ownership and course assignment.** Student scope follows the stored profile/account relation. Teaching scope follows the course assignment and enrollment. A lecturer write requires an active enrollment and locks its row. Scope misses return 404 and an unauthorized role returns 403.

---

# Implementation and database controls

## Authentication and input handling

Django verifies username and password with Argon2id as the preferred hasher. Failure responses are generic for unknown, disabled and incorrect-password cases. A successful login rotates the session key. Logout removes the server session. Session expiration is 30 minutes. Role selection runs through a CSRF-protected POST and revalidates membership.

Sign-in limits are eight attempts per source and username and 48 total attempts per source in a five-minute window. A blocked request receives a generic 429 and Retry-After. Disabling an account changes its session validity counter, so re-enabling it preserves revocation of previous sessions. Changing a password keeps the current session through a key rotation and invalidates other sessions.

Forms validate range, precision, type, size and explicit fields. Template escaping treats user-entered contact data as text. The application serves generic errors, refuses invalid CSRF tokens and limits client-side resources through CSP. Secrets are read from local environment values.

## Database privileges and integrity

| Principal | Permission |
|---|---|
| urs_owner | Trusted migrations, role setup and initial demo records |
| urs_app | CONNECT, schema USAGE and selected table, column and ID-sequence grants |
| urs_app on audit history | SELECT and INSERT only |

PostgreSQL constrains grades to 0.00–10.00, keeps one enrollment per student/course pair, prevents duplicate role memberships and allows only one grade per enrollment. The runtime profile update grant excludes the user foreign key. Withdrawn enrollments retain their history and cannot receive further grade updates.

## Audit transactions

Successful and failed sign-in, sign-out, password and account changes, role assignment/removal, successful grade changes and important denials are logged. Each row has UTC time, actor where known, target, type, result and controlled reason metadata. Successful sensitive writes commit with their events. A denied write rolls back before its denial event is appended. Tests verify that a failed audit insert rolls back the corresponding grade change.

---

# Test plan and results

[[results]]

Testing used Django's HTTP client with CSRF checks, Playwright for stored-text rendering, a disposable PostgreSQL test database and a separate runtime identity for privilege checks. The separate browser acceptance flow starts from a new student account and progresses through Administrator, Registrar, Lecturer, Student and Security Auditor views against the regular web service.

| Area | Representative outcomes |
|---|---|
| Authentication | Invalid and disabled logins use the same message. Logout deletes the server session. Password rotation, disable/re-enable and login quotas have dedicated checks. |
| Authorization | Student ownership and lecturer scope are enforced. Registrar and Auditor are blocked from forbidden writes. Dual roles do not combine. |
| Validation and rendering | Invalid scores fail both form and database checks. A quoted literal is treated as username data. Browser rendering preserves benign markup as literal text. |
| Audit and database | Required events persist, denied scores stay unchanged, and runtime grants are restricted. Audit logs exclude passwords and sessions. |

T18 and T19 cover defensive input variants. The assignment's literal injection-string and executable script inputs were not run. T04 verifies the deleted session row and protected access after logout without resubmitting a session token. PostgreSQL privilege metadata establishes the absent audit mutation grants.

The evidence directory includes the console, JUnit output, redacted password samples, runtime grants and browser captures. The per-case result sheet and test plan are in `docs/test-results.md` and `docs/test-plan.md`. The evidence index records the native and container checks separately.

---

# Remaining risks and conclusion

Risk rates combine likelihood and impact under a typical institutional deployment. The verified setup is local and synthetic. The detailed ratings and controls are in `docs/security-review.md`.

| Remaining limitation | Likelihood / Impact / Risk | Improvement and status |
|---|---|---|
| No MFA for privileged accounts | Medium / High / High | Add phishing-resistant verification. Pending. |
| Quotas share a source address and distributed attempts can take multiple quotas | Medium / Medium / High | Add a trusted gateway policy and monitoring. Local fixed-window limits are implemented. |
| Privileged database operators can change historical audit rows | Low / High / Medium | Add an independent audit sink and integrity verification. Pending. |
| Admin can delegate high-risk roles to another account | Medium / High / High | Add independent approval. Self-management prevention and audit are implemented. |
| Only loopback HTTP was exercised | Low / High / Medium | Validate trusted HTTPS termination and secure cookies. Pending. |
| Backup and recovery remain unverified | Medium / High / High | Add encrypted backups and a restore exercise. Pending. |

## Conclusion

The system enforces role and object scope before access, keeps protected state intact when writes are denied, and records sensitive activity through a runtime identity with limited database privileges. The group must confirm stack approval, validate the final submission name, review actual individual contributions and record the demonstration.

## Individual contribution summary

The assignment assigns A to threat/design, B to authentication/implementation, and C to database/testing/audit. Member identities, actual work, hours, commit references and peer review remain pending team input. The repo includes an editable statement template.

## References

- Faculty of Information Technology, Information Security Group Assignment, 2026–2027, pp. 1–8.
- Django 5.2 documentation, Using the Django authentication system. https://docs.djangoproject.com/en/5.2/topics/auth/default/
- PostgreSQL 16 documentation, Privileges. https://www.postgresql.org/docs/16/ddl-priv.html
