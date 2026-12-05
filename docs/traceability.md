# Assignment traceability

The final Compose/Chromium run recorded 158 collected, 158 passed, 0 failed, 0 skipped, including T01–T57. The V4 scenario matrix covers the product extension. [Final verification](../evidence/final/2026-12-05/verification.md) · [V4 scenario matrix](upgrade/v4/acceptance-matrix.md)

| ID | Assignment pages | Control or deliverable | Implementation | Verification | Status | Primary area |
|---|---|---|---|---|---|---|
| REQ-01 | 1 | URS data model, five roles, multiple memberships, default deny | `source/urs/models.py`, `policy.py`, `views.py` | T01, T06–T17, T23, T40–T43 | Verified | B |
| REQ-02 | 2 | Generic username/password auth, Argon2id, disabled accounts and session invalidation | `source/config/settings.py`, `source/urs/views.py`, `session_lifecycle.py` | T01–T05, T26, T30, T38, T44–T50 and E3-ASG-04 | Verified within test scope | B |
| REQ-03 | 2 | Server policy, ownership and course scope, duties, unchanged denied writes | `policy.py`, `http.py`, `views.py` | T06–T17, T20, T23–T29, T35–T42 | Verified | A/B |
| REQ-04 | 2 | ORM, validation, safe encoding/errors, secrets, DB grants and audit | `forms.py`, `http.py`, templates, `permissions.sql` | T18–T22, T25, T32–T34, T39, T54–T57 · [Final verification](../evidence/final/2026-12-05/verification.md) | Verified within test scope | B/C |
| REQ-05 | 2–3 | Threat table, assets, actors, trust boundaries, DFD | [Threat model](threat-model.md), [Architecture](architecture.md) | [Report](../report.pdf) and [rendered diagram](diagrams/system-flow.png) | Implemented | A |
| REQ-06 | 3 | Role matrix and short explanation | [Matrix](access-control-matrix.md), [Policy](access-control-policy.md) | Route mapping, T06–T17, T23–T24 | Implemented | A |
| REQ-07 | 4 | Secure implementation using starter or approved stack | `source/`, `database/` | [Technology decision](decisions.md) | Existing stack confirmed by the project owner for the continuation | B/C |
| REQ-08 | 4 | Required audit events and safe fields | `Audit`, `http.audit()`, view transactions | T01, T02, T07, T10, T16, T20, T22, T31, T34, T35, T39 | Verified | C |
| REQ-09 | 4–6 | Repeatable security cases and individual results | `tests/`, `scripts/smoke_demo.py`, [Test plan](test-plan.md) | [Test results](test-results.md) · [Final verification](../evidence/final/2026-12-05/verification.md) | Verified. Category minima met, including literal T18 and T19 coverage. | C |
| REQ-10 | 6 | Remaining risks and recommendations | [Security review](security-review.md) | Report and control inventory | Implemented | A/C |
| REQ-11 | 6–7 | Genuine member statements and peer review | [Template](../contribution/statement-template.md) | Actual names, hours, commits and peer review | Pending team input | Team |
| REQ-12 | 7–8 | Source, DB SQL, report, evidence, official naming and video | [README](../README.md), [report](../report.pdf), [video status](../demo-video-link.txt) | [Evidence index](../evidence/evidence-index.md), [review checklist](upgrade/release-checklist.md) | Local review deliverables prepared; official identifiers and recorded video pending | Team |

## Mandatory test comparison

The test plan gives preconditions, actor and actions. The results sheet records the assignment cases and links to the full suite. [Test plan](test-plan.md) · [Test results](test-results.md)

| ID | Required scenario | Verified outcome | Assignment coverage |
|---|---|---|---|
| T01 | Correct credentials | Student signs in and reads the protected profile. | Verified |
| T02 | Incorrect credentials | Generic failure and no authenticated session. | Verified |
| T03 | Disabled credentials | Authentication refused. | Verified |
| T04 | Prior session reused after logout | A separate test client presented the already invalidated synthetic identifier. Protected GET and CSRF-valid POST redirected to sign-in, the profile remained unchanged and fresh sign-in did not revive the old session. E3-ASG-04 supplements the original case. | Verified locally |
| T05 | Inspect saved passwords | Salted Argon2id hashes validate and differ; evidence masks the hash contents. | Verified |
| T06 | Student reads own grade | Only the student's grade is returned. | Verified |
| T07 | Student requests another record | Scoped denial and audit metadata. | Verified |
| T08 | Student directly submits a grade change | Forbidden and stored grade unchanged. | Verified |
| T09 | Lecturer reads an assigned roster | Assigned roster visible; other roster out of scope. | Verified |
| T10 | Lecturer modifies an assigned grade | Score and success event persist; the U3 tests check revision history. | Verified |
| T11 | Lecturer attempts an unassigned grade change | Scoped denial, grade unchanged and denial event. | Verified |
| T12 | Registrar creates enrollment | Active enrollment persists. | Verified |
| T13 | Registrar modifies a grade | Forbidden and grade unchanged. | Verified |
| T14 | Auditor reads logs | Events and policy available read-only. | Verified |
| T15 | Auditor modifies student record | Forbidden and record unchanged. | Verified |
| T16 | Administrator assigns a role | Membership and audit event persist. | Verified |
| T17 | Administrator reads grades without academic role | Forbidden and grade register stays private. | Verified |
| T18 | SQL injection in login or search | T54 returned generic login errors without a session, database errors or data changes and audited the failures. T55 returned no matching rows in the tested role-scoped searches. [Final verification](../evidence/final/2026-12-05/verification.md) | Verified |
| T19 | Script input stored and displayed | T56 rendered the stored input as text in Chromium without creating elements from the input or opening dialogs. T57 confirmed server-side HTML encoding. [Final verification](../evidence/final/2026-12-05/verification.md) | Verified |
| T20 | Denied privileged action logged | The event contains controlled denial metadata. | Verified |

## Category minimums

The test selections below demonstrate the assignment category minimums.

| Category | Minimum | Fully executed examples |
|---|---:|---|
| Authentication | 5 | T01, T02, T03, T05, T26 |
| Authorization | 10 | T06–T17 (12 cases) |
| Injection or input validation | 3 | T21, T29, T51 (score bounds, field allowlist, search length), T54–T57 (literal SQL injection and stored script inputs) |
| Audit logging | 2 | T20, T31 |
| Original additions | 5 | T21–T57 |

See the [local release gates](upgrade/release-checklist.md#final-assignment-closure--2026-12-05).
