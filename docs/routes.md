# Route policy

| Route | Methods | Actor and scope | Effects / audit |
|---|---|---|---|
| `/health/live/`, `/health/ready/` | GET, HEAD | Public status on the configured listener | Minimal process liveness and database readiness. Readiness returns HTTP 503 during a database failure. |
| `/login/` | GET, POST | Public | Login success/failure |
| `/logout/` | POST | Current session | Flush and logout event |
| `/account/password/` | GET, POST | Current enabled session | Verify current password, rotate current session, invalidate other sessions and audit |
| `/account/sessions/` | GET, POST | Current enabled session, own account | Show current session timing or revoke other sign-ins, keep current browser and audit the change |
| `/roles/select/` | GET, POST | Enabled account, current memberships | Select one role, rotate session and log |
| `/` | GET | Enabled account | Workspace for active role or role selection |
| `/student/profile/` | GET | Student, own | Read profile |
| `/student/profile/<id>/contact/` | GET, POST | Student, own | Update contact with audit; scope denial logged |
| `/student/enrollments/`, `/students/<id>/grades/` | GET | Student, own | Scoped read and record denial audit |
| `/student/transcript/`, `/registrar/students/<id>/transcript/` | GET | Student, own, or Registrar | Private print-friendly transcript with the applicable academic scope |
| `/lecturer/courses/`, `/lecturer/courses/<id>/roster/` | GET | Lecturer, assigned course | Scoped read and record denial audit |
| `/grades/<id>/edit/`, `/enrollments/<id>/grade/new/` | GET, POST | Lecturer, assigned and active enrollment | Grade event or write-denial event |
| `/grades/<id>/history/` | GET | Student, own, Lecturer, assigned, or Registrar | Read scoped grade revisions |
| `/registrar/students/`, `/registrar/students/new/`, `/registrar/students/<id>/edit/` | GET on list; GET, POST on forms | Registrar | Create with eligible account, edit allowed fields, audit changes |
| `/registrar/enrollments/`, `/registrar/enrollments/new/`, `/registrar/enrollments/<id>/status/` | GET on list; GET, POST on forms | Registrar | Create and change status, audit changes |
| `/registrar/grades/` | GET | Registrar | Read register and log access denials |
| `/auditor/logs/`, `/auditor/logs/<id>/`, `/auditor/policy/` | GET | Security Auditor | Read paginated audit metadata, event detail, policy and memberships |
| `/accounts/users/`, `/accounts/users/new/`, `/accounts/users/<id>/disable/`, `/accounts/users/<id>/enable/`, `/accounts/users/<id>/roles/` | GET on list; GET, POST on forms | System Administrator | Account and role mutations are audited, and self-management is refused |

Anonymous requests to protected views redirect to sign-in. An unauthorized role gets 403. A record outside the actor's scope or absent returns 404. Invalid form data returns 400 and unsupported methods return 405. POST requires a valid CSRF token.

Sign-in attempts above the quota return HTTP 429 and Retry-After. The account list, student list, enrollment list, grade register and lecturer roster accept an optional `q` filter of up to 80 characters. The filter runs on the role-scoped queryset.

Audit filters accept `from_date` and `to_date` (inclusive UTC dates), `actor` (numeric account ID), `event`, `result`, and `request_id` (UUID). The existing exact-day `date` query remains valid on its own. Audit pages contain at most 20 rows and carry the upper event ID from the first page.
