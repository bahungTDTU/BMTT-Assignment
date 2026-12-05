# U7 local release review

Review date 2026-12-05. The package is a **local assignment review ZIP**. The official course submission and public deployment have separate gates.

## Engineering checks

| Gate | State | Evidence or condition |
|---|---|---|
| G01 Baseline and preservation | Verified locally | Source baseline `352a4dc8b71303263a8a98868408dadb611068e1`; local changes, historical evidence and the user's project status file are retained. [Ledger](progress.md) |
| G02 Assignment tests and regression | Partial | All 53 original test IDs remain in the 89-case suite. Category minimums are demonstrated. The original T04, T18 and T19 scenario wording has narrower executed variants. [Comparison](../traceability.md#mandatory-test-comparison) |
| G03 Role workflows and scope | Verified locally | Five-role browser workflow from extracted archive source, positive and negative tests, and scope checks on lists, search, routes and dashboard metrics. [U7 evidence](../../evidence/enterprise/README.md#u7) |
| G04 Authentication and authorization | Verified within tested scope | Role and account revocation, CSRF, safe errors, credential handling and safe rendering. Original variant limits are in G02. [Security verification](security-verification.md) |
| G05 Academic integrity | Verified locally | Assigned Lecturer writes, read-only Registrar grade register, record isolation, grade conflicts and trusted provisioning. [Academic history](adr/0001-academic-identity-and-grade-history.md) |
| G06 PostgreSQL and audit | Verified locally | Runtime grants and denied audit mutations after recovery, transactional success and denied-action records. [U5 evidence](../../evidence/enterprise/README.md#u5) |
| G07 Install, upgrade and recovery | Verified locally | Fresh demo and HTTPS staging built from extracted source, synthetic baseline migration, repeat setup, empty-volume restore, matching digests and restored login. [Migration and recovery](migration-plan.md) |
| G08 Accessibility | Verified for reviewed screens | Desktop and mobile axe, keyboard, contrast, validation and history checks. Physical devices and screen readers remain outside the reviewed scope. [Accessibility review](accessibility-review.md) |
| G09 Local staging | Verified locally | Non-root Gunicorn and Nginx, isolated database, loopback HTTPS, safe health responses and documented HSTS warnings. [Runbook](operations-runbook.md) |
| G10 Delivery and security review | Verified for the reviewed scope | GitHub Actions passed on the merged U0–U7 baseline. The follow-up staging database image excludes the upstream layer containing `gosu`. Docker Scout found zero critical or high findings on the inspected `linux/amd64` image. Later revisions have their own branch checks. [Evidence](../../evidence/enterprise/2026-12-05-release/verification.md) |
| G11 Benchmarks | Verified locally | Ten synthetic users, request and Django timing correlation, query counts and eight committed grade revisions. [Workload report](performance-plan.md) |
| G12 Documentation | Verified locally | Design constraints, data and sequence diagrams, access policy, threat model, routes, DB security, runbook and traceability aligned with code. [System design](system-design.md) |
| G13 Written report and review structure | Local review | Eight-page report covering the original report topics. Package includes source, migrations, SQL, tests and indexed evidence. Human submission items stay visible in G14. [Report](../../report.pdf) |
| G14 Human submission inputs | Open | Instructor approval, official identifiers, three genuine contribution PDFs, team recording and accessible link. |
| G15 Honest release scope | Verified | Extensible core tested locally. MFA, controlled exports, external audits, public deployment and coverage beyond the assessed scope remain outside this release review. |

## Submission audit

The assignment accepts one archive or repository with the official name `ClassID_GroupID_StudentID`. The review archive uses `URS_U7_REVIEW/` while the identifiers are unconfirmed.

| Required item | Local review contents | Official submission state |
|---|---|---|
| `README.md` and runnable source | Setup, default demo, test and secure local staging instructions; packaged implementation and Compose files | Technical material prepared |
| `report.pdf` | Eight A4 pages. The editable report and rendered diagram sources are included. | Group identity pending |
| `database/schema.sql` and `database/seed-data.sql` | Reference schema, synthetic seed, migrations and privileges | Technical material prepared |
| `tests/` and `evidence/` | Original and enterprise tests, role captures, redacted hash evidence, benchmark and audit proof | Three exact mandatory variants remain partial |
| `contribution/member-a.pdf`, `member-b.pdf`, `member-c.pdf` | Editable statement template and the assignment role allocation | Three actual signed-off statements pending |
| `demo-video-link.txt` | Pending entry and an eight-minute [recording outline](../demo-script.md) | Record and confirm link access and duration |

## Steps before the group submits

- [ ] Confirm instructor approval for the Django/PostgreSQL stack.
- [ ] Confirm the official class, group and student identifier, then populate the report with verified group information and use the exact required package or repository name.
- [ ] Have each member complete and review a PDF containing their actual tasks, commit references, decisions, problems solved, approximate hours and the other members' contributions.
- [ ] Record a video of at most eight minutes covering the required syllabus items. Open the link as someone outside the team to check its permissions before replacing the pending entry.
- [ ] Review the three partial mandatory scenarios against the marking expectations and record the instructor's guidance.
- [ ] Confirm the GitHub Actions result for the exact revision selected for submission. The workflow runs on `main` and `upgrade/urs-enterprise`.
- [ ] Rebuild and inspect the official ZIP or repository tree once the human-dependent contents are supplied.

The review builder includes the submission-relevant source, documentation and synthetic evidence. Generated environment files, TLS material, database archives, caches, Git metadata and private workspace status are excluded. Rebuild the local archive with `python scripts/build_submission_review.py`. A clean Compose test revealed an implicit role prerequisite and the shared fixture now provisions it. The focused test, extracted-source suite and native suite passed after the fix. [U7 evidence](../../evidence/enterprise/README.md#u7)
