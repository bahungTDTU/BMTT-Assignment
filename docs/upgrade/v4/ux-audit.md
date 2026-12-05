# V4 baseline UX audit

Reviewed a fresh synthetic V3 demo on Edge at 390, 768 and 1440 CSS px. The fixture includes one synthetic account and record added by the five-role smoke. The walkthrough is an engineering review of seeded personas. [Before captures and verification](../../../evidence/enterprise/2026-12-05-v4-00/verification.md)

| Issue | Impact and reproduction | Planned acceptance |
|---|---|---|
| UX-01 · Medium · Shared shell | On a phone, sign in and open any worklist. The account links and wrapping navigation fill a large fraction of the first screen. | Compact topbar and keyboard-operated drawer at 320/390/768. Main content starts earlier with authorized navigation still available. |
| UX-02 · Medium · Five overviews | Open the workspace in each role. Summary counts lack contextual task links. | Each overview provides a short set of actual actions and labels the scope represented by each metric. |
| UX-03 · Medium · Lecturer and Auditor | Open the roster or audit history on a phone. Stacked totals and a long filter form delay access to current results. | Compact scoped totals, preserved controls, and a table-focused mobile flow. |
| UX-04 · Medium · Administration | Inspect the account worklist at 390 px. The last actions extend outside the initial view inside the scrollable table. | Make the scroll region discoverable and keep row actions reachable. Preserve meaningful columns. |
| UX-05 · Medium · Registrar | Open an enrollment CSV preview. Confirmation and the choose-another-file link wrap into one visual sequence. | Separate pending summary, preview rows and explicit commit or start-over. |
| UX-06 · Medium · Shared forms | Open contact/password management. The generic form layout gives little context about the effect of saving or where to return. | Contextual return paths, durable success feedback and an accessible validation summary without echoing secrets. |
| UX-07 · Low · Shared sign-in | In the desktop before capture, the introduction dominates the real sign-in form. | Primary form heading near credential fields, consistent challenge styling and a single responsive hierarchy. |

Retain safe errors, CSRF, object checks, MFA, scoped data and existing audit. The V4 stages proceed from shared tokens and shell to Student, Lecturer, Registrar, security/administration, full-route consistency, browser and operational verification, and final local release evidence.
