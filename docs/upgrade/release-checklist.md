# V3 release review

See [V4 release gates](v4/release-gates.md) for the V4 candidate. This checklist records the historical V3 review.

Review date 2026-12-05. The local candidate is the working tree based on `51253aee2dce9507e87984efae9c2031da6134b0` on `upgrade/urs-enterprise`. The [R2 verification receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) binds the executed source to its SHA-256 manifest. Hosted verification for the new work and official submission remain pending.

## Original engineering gates

| Gate | State | Current evidence |
|---|---|---|
| G01 Baseline and preservation | PASS | U0–U7, the 89 historical cases, earlier archives, and the user's project status file remain intact. [Progress ledger](progress.md) |
| G02 Assignment tests and regression | PARTIAL | T04 matches the assignment. The project owner accepted the defensive results for progression. T18 and T19 remain partial against the literal scenarios. All original test IDs run. [Comparison](../traceability.md#mandatory-test-comparison) |
| G03 Role workflows and scope | PASS | All five roles verified on extracted demo source and restored HTTPS, with negative and scoped new-route tests. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| G04 Authentication and authorization | PASS | Role and account revocation, CSRF, scoped MFA and step-up, safe rendering, and safe response behavior. [Security verification](security-verification.md) |
| G05 Academic integrity | PASS | Assigned Lecturer writes, read-only Registrar grade access, GradeRevision integrity, and edit/withdrawal concurrency. [Academic history](adr/0001-academic-identity-and-grade-history.md) |
| G06 PostgreSQL and audit | PASS | Verified restored runtime grants, transactionally recorded events and an independently signed checkpoint. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| G07 Install, upgrade and recovery | PASS | Fresh clean setup, repeat setup, entry upgrade, historic and current restore, plus restored login. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| G08 Accessibility | PASS | 50 desktop/mobile screen pairs and 16 manual checks. Two axe incomplete transcript findings were manually reviewed. [E1 scope](../../evidence/enterprise/2026-12-05-v3-e1/verification.md) |
| G09 Local staging | PASS | Non-root web and proxy, loopback HTTPS, privilege separation and health response under a controlled DB outage. [Runbook](operations-runbook.md) |
| G10 Delivery and security review | PARTIAL | Local review, Python dependency audit and staging image scans passed for the assessed scope. Hosted CI is pending for the candidate. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| G11 Benchmarks | PASS | Actual 392-request workload, matched grade/audit writes and query scaling checks. Warmed reads were slower than U6 and stayed within the existing local target. [Performance comparison](v3/performance-comparison.md) |
| G12 Documentation | PASS | Requirements, system design, runbook, ADRs, verification and release notes reflect the V3 implementation. [V3 handoff](v3/handoff.md) |
| G13 Report and review structure | PASS | Eight A4 pages visually reviewed. The neutral ZIP carries the same tested payload. [R3 receipt](../../evidence/enterprise/2026-12-05-v3-r3/verification.md) |
| G14 Human submission inputs | PARTIAL | Existing stack approved for this project. Official identifiers, contribution PDFs, actual team video and reachable link remain open. |
| G15 Honest release scope | PASS | Local demo and staging only. Assessed and open controls recorded. [Risk review](../security-review.md) |

## V3 qualification gates

| Gate | State | Current evidence |
|---|---|---|
| V3-01 Checkout and preservation | PASS | Entry reconciliation and preserved history. [Checkpoint assessment](v3/checkpoint-assessment.md) |
| V3-02 Exact assignment coverage | PARTIAL | T04 exact, T18 and T19 defensive checks accepted for progression. Their literal assignment scenarios remain unverified. T21–T53 and category minimums retained. [Assignment traceability](../traceability.md#mandatory-test-comparison) |
| V3-03 Regression and clean extraction | PASS | Extracted Windows/Edge and Linux Compose/Chromium each passed 134/134 with zero skips. [R2 JUnit](../../evidence/enterprise/2026-12-05-v3-r2/native-junit.xml) |
| V3-04 Roles and record scope | PASS | Scope tests cover roles, counts, fields, downloads and writes. Five-role browser flows passed. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| V3-05 Identity assurance | PASS | Optional TOTP, pending challenge isolation, single-use codes, recent verification, inventory and revocation. [U8A receipt](../../evidence/enterprise/2026-12-05-v3-u8a/verification.md) |
| V3-06 Audit and grants | PASS | Append-only runtime grants and signed row coverage with changed, missing and uncheckpointed outcomes. [U8B receipt](../../evidence/enterprise/2026-12-05-v3-u8b/verification.md) |
| V3-07 Data exchange | PASS | Bounded role-scoped exports and create-only enrollment preview, confirmation and audit. [U8C receipt](../../evidence/enterprise/2026-12-05-v3-u8c/verification.md) |
| V3-08 Setup, upgrade and recovery | PASS | Original U5 archive and current MFA data restored. Verified operator key recovery remains a locally exercised procedure. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| V3-09 Demo and HTTPS staging | PASS | Two healthy demo services and three healthy HTTPS services. Documented loopback and readiness checks passed. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| V3-10 UI and accessibility | PASS | Scoped desktop/mobile review. Screen-reader, physical-device and independent usability reviews remain open. [E1 receipt](../../evidence/enterprise/2026-12-05-v3-e1/verification.md) |
| V3-11 Measured workload | PASS | Local comparisons, capacity boundaries and functional assertions documented. [E2 receipt](../../evidence/enterprise/2026-12-05-v3-e2/verification.md) |
| V3-12 Dependency, image and hosted CI | PASS | Final local scan scope verified and candidate image IDs recorded. Exact-candidate hosted workflow explicitly pending. [R2 receipt](../../evidence/enterprise/2026-12-05-v3-r2/verification.md) |
| V3-13 Current documentation | PASS | Requirements, architecture diagrams, policy, schema, risk, tests, runbook and ADRs mapped in the [V3 handoff](v3/handoff.md). |
| V3-14 Report and review archive | PASS | Eight A4 pages and a neutral review ZIP tied to the R2-tested runtime manifest. [R3 verification](../../evidence/enterprise/2026-12-05-v3-r3/verification.md) |
| V3-15 Submission inputs | PARTIAL | Project stack approval records the user's instruction. Formal identifiers, true contribution statements, real video/link and submission are pending. |
| V3-16 Release scope and limitations | PASS | TOTP is optional and phishable, checkpoint assurance is bounded, and public deployment and external review are open. [Risk review](../security-review.md) |

## Submission audit

The assignment requires the official root name `ClassID_GroupID_StudentID`. The neutral review root is `URS_V3_REVIEW/`.

| Required item | Neutral review contents | Official submission state |
|---|---|---|
| `README.md` and runnable source | Setup, demo, test and secure local staging instructions, packaged source and Compose files | Technical material prepared |
| `report.pdf` | A4 report and editable sources | Official group identity pending |
| `database/schema.sql` and `database/seed-data.sql` | Reference schema, synthetic seed, migrations and privileges | Technical material prepared |
| `tests/` and `evidence/` | Original and enterprise tests, redacted evidence and local verification | T18 and T19 literal scenarios verified by T54–T57 ([final evidence](../../evidence/final/2026-12-05/verification.md)) |
| `contribution/member-a.pdf`, `member-b.pdf` (two-member group) | Editable statement template and assignment roles | Two genuine statements pending |
| `demo-video-link.txt` | Pending link and [recording outline](../demo-script.md) | Actual recording and link-access verification pending |

## Steps before official submission

- [ ] Record the actual class, group and student identifiers and complete the report identity.
- [ ] Obtain three genuine individual PDFs with actual work, commit references, decisions, problems solved, approximate hours and other members' contributions.
- [ ] Record the demonstration in eight minutes or less. Verify access with an authorized viewer outside the team before replacing the pending link.
- [ ] Record any instructor guidance on the remaining exact T18 and T19 coverage and technology approval.
- [ ] Verify the hosted workflow on the exact commit selected for submission.
- [ ] Assemble and inspect the officially named package once the genuine documents are supplied.

The review builder excludes generated environment files, keys, database archives, caches, Git metadata and private workspace status. Rebuild the neutral archive with `python scripts/build_submission_review.py --archive-root URS_V3_REVIEW --output output/URS_V3_REVIEW.zip`.

## Final assignment closure · 2026-12-05

G02 and V3-02 are **VERIFIED** for assignment coverage. T54–T55 passed for literal T18 and T56–T57 passed for literal T19. This satisfies the earlier T18/T19 coverage checklist item. Official identifiers, genuine contribution PDFs and an accessible video remain pending. The final Compose/Chromium suite recorded 158 collected, 158 passed, 0 failed, 0 skipped. [Final verification](../../evidence/final/2026-12-05/verification.md)
