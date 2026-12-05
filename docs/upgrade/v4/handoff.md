# URS Enterprise 4.0 reviewer handoff

The five application roles are the product personas. The original assignment defines their responsibilities. The 4.0 design makes each role's most common task visible on its workspace and keeps cross-role actions out of the navigation. This work targets the synthetic demo and local HTTPS operations.

## Reviewer walkthrough

Follow the [README launch steps](../../../README.md#run-the-demo). A fresh demo has `db` and `web` healthy. Use separate browser profiles and the generated local account password.

| Role | Start here | Confirm |
|---|---|---|
| Student | Workspace → Recorded grades → Transcript | The count leads to the matching filter. The transcript and its CSV have the same scope. Contact updates survive refresh. |
| Lecturer | Assigned courses → IS101 roster → Edit grade | The saved grade appears in history. A separate stale editor returns 409 and can reopen the current revision. |
| Registrar | Student records → Open record, then Enrollments → Import CSV | Grades are read-only. A reviewable preview shows row count and expiry. The owner can discard or confirm. |
| Security Auditor | Security activity → Audit history → Event detail | Indicator drill-downs use their stated UTC period. Independent checkpoint status is explicit. |
| System Administrator | Accounts → Open account | The view shows identity, status and memberships. Use the dedicated role and account-state confirmation flows. |

All roles can use Account security and Sessions. A dual-role user can inspect the role chooser and verify that navigation follows one selected role. Resize to a narrow viewport and use the Workspace drawer by keyboard. [Task journeys](journeys.md) · [Screenshot atlas](screenshot-atlas.md)

## Technical dossier

| Topic | Source |
|---|---|
| System context, functional and quality requirements, data and service boundaries | [Assignment architecture](../../architecture.md), [system design and sequences](../system-design.md), [DFD](../../diagrams/system-flow.png), [SQL schema](../../../database/schema.sql) |
| Information architecture and design rationale | [Route inventory](route-inventory.md), [UX audit](ux-audit.md), [screen specifications](screen-spec.md), [journeys](journeys.md) |
| Frontend design contracts and decision | [Design system](design-system.md), [server-rendering ADR](adr/0001-server-rendered-design-system.md), [accessibility plan](accessibility-plan.md) |
| Threats, role policy and residual risks | [Threat model](../../threat-model.md), [role matrix](../../access-control-matrix.md), [V4 security review](security-review.md), [remaining risks](../../security-review.md) |
| Actual acceptance and visual evidence | [Scenario matrix](acceptance-matrix.md), [visual review](visual-qa-matrix.md), [evidence index](../../../evidence/enterprise/README.md), [query and workload comparison](performance-comparison.md) |
| Migration, dependencies and operating procedures | [Release gates](release-gates.md), [qualification](../../../evidence/enterprise/2026-12-05-v4-09/verification.md), [operations runbook](../operations-runbook.md), [release notes](release-notes.md) |
| Original assignment | [Traceability](../../traceability.md), [eight-page report](../../../report.pdf), [7:55 demo outline](../../demo-script.md), [video status](../../../demo-video-link.txt), [contribution template](../../../contribution/statement-template.md) |

The institution would need approved data governance, identity integration, TLS infrastructure, external key and backup custody, operational ownership, and an independent accessibility/security assessment before adopting the application. The pack includes reproducible local evidence and pending team inputs.
