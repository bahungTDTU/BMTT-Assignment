# V3 engineering handoff

The working-tree candidate adds optional authenticator verification and stronger session control, signed audit checkpoints, controlled CSV exchange, scoped worklists and local recovery improvements. The normal demo runs PostgreSQL and Django as two services. Local HTTPS staging adds Nginx. [Progress and verification ledger](../progress.md)

## Dossier

| Topic | Source |
|---|---|
| Functional and quality requirements, trust boundaries, ERD and workflow diagrams | [System design](../system-design.md) · [Data-flow source](../../diagrams/system-flow.mmd) · [Rendered data-flow overview](../../diagrams/system-flow.png) |
| Original mandatory scope and role policy | [Assignment traceability](../../traceability.md) · [Role matrix](../../access-control-matrix.md) · [Access policy](../../access-control-policy.md) |
| Security model, release risk and privilege review | [Threat model](../../threat-model.md) · [Risk register](../../security-review.md) · [Route, ASVS and grant verification](../security-verification.md) |
| Database model and synthetic fixtures | [Migrations](../../../source/urs/migrations/) · [Schema](../../../database/schema.sql) · [Grants](../../../database/permissions.sql) · [Seed data](../../../database/seed-data.sql) |
| Design decisions | [Identity and recovery](../adr/0003-factor-and-session-assurance.md) · [Audit checkpoints](../adr/0004-audit-checkpoints.md) · [CSV](../adr/0005-data-exchange.md) |
| Deployment, backup and recovery | [Runbook](../operations-runbook.md) · [Migration plan](../migration-plan.md) · [Performance comparison](performance-comparison.md) |
| Verification and release decisions | [Acceptance matrix](../acceptance-matrix.md) · [Test plan](../../test-plan.md) · [Evidence](../../../evidence/enterprise/README.md) · [Release checklist](../release-checklist.md) |

## Privacy and operation

Keep enrollment and grade data within a user's active role. Transcript and roster CSVs contain personal data already visible to the exporter. Protect generated copies and set retention before using live records. Enrollment upload data expires from its private preview and stays outside backups. Use trusted `prune_auth_state` for bounded cleanup.

Keep backups, historical MFA encryption keys, audit signer keys and the verifier's public key/receipt under appropriate separate custody. Verify both the restored authenticator and independent checkpoint during a recovery exercise. Download events describe generation. Signed checkpoints cover their selected rows and later rows require their own review. Both are point-in-time evidence.

Optional TOTP leaves account enrollment a local policy decision. Public hosting, phishing-resistant identity, independent usability or screen-reader review, real academic data and continuous external audit delivery are outside the verified scope. Local performance was measured with a short synthetic workload on one machine. [Performance comparison](performance-comparison.md)

## Release and course submission

Start the extracted demo with `python scripts/run_demo.py start`. Use disposable PostgreSQL for tests. The technical review includes evidence and exact-source checks for 134 cases each on Windows/Edge and Linux/Chromium. Hosted verification awaits an authorized candidate commit. The project owner accepted the existing stack for this project and the defensive T18/T19 results for engineering progression. At the 2026-12-05 V3 handoff, literal T18 and T19 coverage was partial.

The neutral archive uses `URS_V3_REVIEW/`. The official team still needs to confirm the class, group and student identifiers, obtain the three real contribution PDFs, and record and verify a permitted link to the eight-minute-or-shorter demo. Use the [recording outline](../../demo-script.md) and [contribution template](../../../contribution/statement-template.md).

## Final assignment closure · 2026-12-05

The final assignment run closes the literal coverage gap recorded at V3 handoff. T54–T55 passed for T18 and T56–T57 passed for T19. The final Compose/Chromium suite recorded 158 collected, 158 passed, 0 failed, 0 skipped. [Final verification](../../../evidence/final/2026-12-05/verification.md)
