# V4 redesigned surface review

Scope is the synthetic local and HTTPS staging environment. The original assignment rules and [role policy](../../access-control-policy.md) remain authoritative.

| Surface | Control and evidence |
|---|---|
| Role shell | The server renders navigation and tasks using the active role's actions. Browser state does not union roles. Direct role and record denials remain tested. |
| Asset execution | One same-origin script enhances the native menu, password visibility and validation focus. CSP retains default deny, self-only scripts/styles, form target restriction and frame prohibition. No remote assets, browser storage, dynamic HTML insertion or evaluation are used by the app script. |
| New detail routes | Registrar detail uses the existing Student edit action and scoped queryset. Its grades are read-only. Account detail uses the existing Admin-only account-read action and exposes username, status and memberships. |
| Worklist context | Search and pagination retain known validated keys. Grade continuation uses a named roster route, not an arbitrary browser-supplied redirect. Escaping remains in Django templates. |
| Protected confirmations | Revocation, import discard/commit and account changes retain explicit POST and CSRF. Step-up resumes an authorized GET in the same role and the operator must still confirm the change. |
| CSV and academic state | Bounded CSV, formula-shaped cell neutralization, preview ownership and atomic grade/enrollment checks remain. Preview discard removes only the current owner's live preview. |
| Audit and recovery | Append-only runtime grants remain. The browser does not assert a signed checkpoint was verified. The trusted operator retains the independent receipt/key and explicit coverage. |
| Academic variants | T04 matches the original scenario. Final assignment verification passed T54–T55 for literal T18 and T56–T57 for literal T19. [Final verification](../../../evidence/final/2026-12-05/verification.md) |

The security and privacy limitations of optional TOTP, operator key custody, authorized CSV distribution and production deployment retain their existing [risk dispositions](../../security-review.md). Final image, dependency and recovery evidence is recorded in V4-09.
