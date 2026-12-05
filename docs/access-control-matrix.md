# Access-control matrix

The matrix uses the selected role for the current request. A dash is an explicit denial. OWN uses the stored profile account link. ASSIGNED requires a teaching assignment for the enrollment's course. Lecturer rosters contain student names and codes rather than profile contact information.

| Operation | Student | Lecturer | Registrar | Security Auditor | System Administrator |
|---|---|---|---|---|---|
| Read student profile | OWN | — | All | — | — |
| Read enrollment / course information | OWN | ASSIGNED | All | — | — |
| Read roster | — | ASSIGNED | — | — | — |
| Update contact information | OWN | — | All, via record edit | — | — |
| Create or edit student records | — | — | All, eligible Student account for creation | — | — |
| Create enrollment / change status | — | — | All | — | — |
| Read grades | OWN | ASSIGNED | All | — | — |
| Read grade revision history | OWN | ASSIGNED | All | — | — |
| Open private transcript | OWN | — | All | — | — |
| Export transcript CSV | OWN, filtered | — | — | — | — |
| Export roster CSV | — | ASSIGNED, filtered | — | — | — |
| Confirm enrollment CSV preview | — | — | Create-only after recent verification | — | — |
| Create or update grades | — | ASSIGNED, active enrollment | — | — | — |
| Read audit history / security activity / access-control configuration | — | — | — | Read only | — |
| List, create, disable or re-enable accounts | — | — | — | — | All accounts, except self status changes |
| Assign or remove roles | — | — | — | — | Other accounts only |
| Hard-delete academic records or accounts | — | — | — | — | — |
| Edit courses, teaching assignments, policy or audit rows | — | — | — | — | — |

All enabled accounts may sign in, sign out, change their own password, revoke their other sessions, manage their own optional TOTP after recent verification and select a currently assigned role. The web application appends security events internally. Registrar creation can read usernames for eligible enabled Student accounts without profiles.
