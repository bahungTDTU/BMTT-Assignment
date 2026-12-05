# V4-06 security workspaces verification

Date 2026-12-05. Working tree based on `43ac059`. Auditor screens use real UTC counts, structured event metadata, request history and an explicit unknown state for independent checkpoints. Administrator directory filters and account detail use existing account-read policy. Credential changes and revocation remain owner-scoped. Recent verification returns to a server-selected GET in the same active role. It does not resubmit the sensitive change.

- 91 native Windows tests passed in 42.14 s, including MFA, recovery replay, owner-only revocation, protected resume, audit and account role boundaries.
- 87 Edge observations on the main demo plus 46 on a fresh MFA demo had no whole-page overflow, page errors or external requests. The actual MFA browser flow enrolled a factor, rejected an invalid challenge and accepted an issued recovery code. Only the empty challenge and safe error were captured.
- Five-role live smoke passed in Edge after scoping existing link checks to the intended workspace landmark. The new overview links legitimately share destination names with navigation. The assertion that the non-active role's link is absent still checks the full page.

[Auditor overview](ui/auditor-overview-1440.png) · [Activity](ui/security-activity-1440.png) · [Mobile event detail](ui/audit-detail-390.png) · [Policy](ui/audit-policy-390.png) · [Account detail](ui/admin-account-detail-1440.png) · [Account directory](ui/accounts-390.png) · [Role change](ui/manage-roles-390.png) · [Own security](ui/security-390.png) · [Sessions](ui/sessions-390.png) · [MFA challenge](ui/factor-challenge-390.png) · [MFA error](ui/factor-error-390.png)
