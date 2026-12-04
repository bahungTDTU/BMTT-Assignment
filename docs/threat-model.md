# Threat model

Assets are password hashes, session identifiers, role membership, student contact data, enrollment, grades, audit history, secrets and database backups. Actors include all five URS roles, unauthenticated visitors, an incorrectly authorized or compromised account, trusted setup operators and infrastructure administrators. The diagram shows the browser/web, web/database and setup/runtime boundaries. Production data is outside this synthetic environment.

| Threat and affected boundary | Impact | Control | Evidence / residual |
|---|---|---|---|
| Account compromise at sign-in | Credential theft could expose the account's permitted records and actions | Argon2id, generic errors, secure cookie defaults, disabled-account checks and login attempt limits | T01–T05, T26, T30, T44–T50. MFA and distributed gateway controls are pending. |
| Privilege escalation via roles and forms | Academic or account-management access could exceed authorization | Central default deny, single active role, actual membership checks, eligible-account selector and field allowlists | T16–T17, T23–T24, T27, T29, T40. Admin delegation remains sensitive. |
| Insecure direct object reference at record endpoints | A student record or grade could be exposed to another account | Scope ownership and teaching predicates in database queries | T07, T09, T11, T37. New routes require the same review. |
| SQL injection at input/database boundary | Data disclosure or data changes through an unsafely composed query | Django ORM, parameter binding and field validation, constrained DB identity | T18, T21, T33. New SQL requires review. |
| Cross-site scripting through stored text | Browser execution under an authenticated session | Auto-escaped templates, no application JavaScript, restrictive CSP | T19 safe literal-text verification in Chromium. |
| Unauthorized grade change | Academic integrity loss | Active enrollment and teaching checks, range constraint and auditable transactions | T08, T10–T11, T13, T21, T28, T39. Trusted operators remain privileged. |
| Audit log tampering at evidence store | Loss or misleading alteration of accountability | Runtime INSERT/SELECT only, separate owner, Auditor read route | T20, T22, T33, T36. Owner can still change history. |
| Sensitive records or credentials in output/logs | Exposure to unintended readers | Minimal scoped views, local secrets, generic errors, structured audit metadata | T17, T32, T34. Operational handling still matters. |
| Cross-site request forgery at browser boundary | A signed-in user's request could be induced by another site | Django CSRF middleware, safe GET behavior, SameSite cookies | T25, T38. Depends on correctly configured deployment. |
| Stale session or revoked role | Continued access after logout, disable or role removal | DB session invalidation, login and password rotation, account validity counter and current membership checks | T04, T24, T26, T38, T46, T48, T50. Stolen active sessions are still sensitive. |
