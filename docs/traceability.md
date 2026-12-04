# Assignment traceability

| ID | Assignment pages | Control or deliverable | Implementation | Verification | Status | Primary area |
|---|---|---|---|---|---|---|
| REQ-01 | 1 | URS data model, five roles, multiple memberships, default deny | `source/urs/models.py`, `policy.py`, `views.py` | T01, T06–T17, T23, T40–T43 | Verified | B |
| REQ-02 | 2 | Generic username/password auth, Argon2id, disabled accounts, session invalidation | `config/settings.py`, `views.py`, `login_throttle.py` | T01–T05, T26, T30, T38, T44–T50 | Verified within test scope | B |
| REQ-03 | 2 | Server policy, ownership and course scope, duties, unchanged denied writes | `policy.py`, `http.py`, `views.py` | T06–T17, T20, T23–T29, T35–T42 | Verified | A/B |
| REQ-04 | 2 | ORM, validation, safe encoding/errors, secrets, DB grants and audit | `forms.py`, `http.py`, templates, `permissions.sql` | T18–T22, T25, T32–T34, T39 | Implemented; see T18/T19 input scope | B/C |
| REQ-05 | 2–3 | Threat table, assets, actors, trust boundaries, DFD | [Threat model](threat-model.md), [Architecture](architecture.md) | Report and rendered diagram | Implemented | A |
| REQ-06 | 3 | Role matrix and short explanation | [Matrix](access-control-matrix.md), [Policy](access-control-policy.md) | Route mapping, T06–T17, T23–T24 | Implemented | A |
| REQ-07 | 4 | Secure implementation using starter or approved stack | `source/`, `database/` | Runs on the provisional stack | Instructor approval pending | B/C |
| REQ-08 | 4 | Required audit events and safe fields | `Audit`, `http.audit()`, view transactions | T01, T02, T07, T10, T16, T20, T22, T31, T34, T35, T39 | Verified | C |
| REQ-09 | 4–6 | Repeatable security cases and individual results | `tests/`, `scripts/smoke_demo.py`, [Test plan](test-plan.md) | [Results](test-results.md), [evidence](../evidence/evidence-index.md) | Executed variants documented | C |
| REQ-10 | 6 | Remaining risks and recommendations | [Security review](security-review.md) | Report and control inventory | Implemented | A/C |
| REQ-11 | 6–7 | Genuine member statements and peer review | [Template](../contribution/statement-template.md) | Actual names, hours, commits and peer review | Pending team input | Team |
| REQ-12 | 7–8 | Source, DB SQL, report, evidence, official naming and video | [README](../README.md), [report](../report.pdf), [video status](../demo-video-link.txt) | [Evidence index](../evidence/evidence-index.md) | Class/group IDs and team recording pending | Team |
