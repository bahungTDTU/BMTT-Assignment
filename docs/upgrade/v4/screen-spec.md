# Screen specifications

The [route inventory](route-inventory.md) is authoritative for the actual scope and accepted methods. These specifications describe UI direction and required state coverage. The stage ledger records what is implemented and verified.

| Screen family | Entry and main task | Secondary and recovery behavior |
|---|---|---|
| Access and identity | Sign in, verify factor or select role. One form action per step. | Generic rejected credentials, expired challenge, safe return to sign-in and non-secret help. |
| Student | Find private profile, enrollments and transcript. Edit contact only. | Preserve term/search scope in export and show unrecorded or withdrawn outcomes explicitly. |
| Lecturer | Find an assigned offering, review roster, edit one eligible grade. | Preserve revision, separate history, retry safely after stale revision and retain filtered CSV scope. |
| Registrar | Search student and enrollment worklists, create or update scoped records. | Access read-only grades. Distinguish confirmation, import preview, atomic commit and invalidated preview. |
| Security Auditor | Review UTC signals, locate events and follow request correlation. | Present read-only policy, exact filter state, and uncertainty about independent checkpoint verification. |
| System Administrator | Find an account, create, review roles or change status. | State the scope of enable/disable and role changes. Preserve self-action and academic-denial rules. |
| Own security | Review current authenticator/session state and change credentials under existing controls. | Safely display secrets only when authorized and issued, report actual revocation and allow supported recovery. |
| Exceptions | Explain the recoverable state and choose an authorized return link. | Preserve generic missing/denied outcomes and keep service error independent from session data. |
