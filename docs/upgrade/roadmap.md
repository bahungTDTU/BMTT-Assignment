# Enterprise upgrade roadmap

The [progress ledger](progress.md) records execution. The [acceptance matrix](acceptance-matrix.md) ties a gate to actual evidence.

| Stage | Priority | Scope and dependency | Advance when |
|---|---|---|---|
| U0 Baseline | P0 | Reconcile repository, assignment and evidence. Preserve the original test suite. | Inventory, reruns, observed gaps and migration strategy are recorded. |
| U1 Stabilize | P0 | Address confirmed authorization, database, and protected-response issues identified in U0. | Regression cases and effective grants pass under the real runtime account. |
| U2 UX foundation | P1 | Keep templates and local CSS. Improve navigation and role-isolated workspace pages. | Five normal role flows, mobile layout and selected keyboard behavior pass. |
| U3 Academic lifecycle | P1 | Improve grade and enrollment integrity, transcript/history and additive academic modeling where justified. | Existing academic data survives an isolated upgrade and workflow/concurrency checks pass. |
| U4 Security operations | P0/P1 | Harden session ergonomics and the Auditor workspace within original role rules. | Auth, revocation, role boundaries and redacted auditing pass. |
| U5 Runtime and DevSecOps | P0/P1 | Add a local production-like profile, health and restore tools. Preserve the assignment profile. | Cold startup, nonprivileged runtime, release checks and isolated restore pass. |
| U6 Verification | P0/P1 | Full regression, representative accessibility, bounded workloads and query measurements. | Evidence identifies the build, environment and measured limitations. |
| U7 Release | P1 | Reconcile documentation, diagrams, report, evidence and submission structure. | Checklist matches verified behavior and human requirements remain explicit. |
| U8 Advanced | P2 | MFA, controlled export and enhanced integrity when approved and scoped. | Feature-specific design and evidence exist. |

Scope decisions remain with the assignment's authority. Catalog and teaching setup stay outside web roles. No changes expand registrar grade rights or administrator access to academic records.
