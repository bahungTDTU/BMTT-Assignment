# V4 route and state inventory

The section names are the areas users see in URS. The route names below refer to the Django entry points. Account and record scope follows the active role and the server-side [access policy](../../access-control-policy.md). Browser evidence identifies which states were exercised at an individual gate.

| Area and screen | Reverse URL name | Method | Scope and expected states |
|---|---|---|---|
| Sign in | `login` | GET, POST | Guest. Default, generic failure, rate-limited and authenticated redirect. |
| Verify sign-in | `factor_login` | GET, POST | Pending challenge only. Current authenticator or saved recovery code and generic verification failure. |
| Workspace overview | `dashboard` | GET | One active role. Each role sees only its scoped summary. Missing role redirects to selection. |
| Change active role | `select_role` | GET, POST | Enabled own account. Show assigned choices and reject invalid selection. |
| Update own password | `change_password` | GET, POST | Enabled own account. Factor assurance applies as before. |
| Session inventory | `account_sessions` | GET, POST | Own current and other sessions. Protected bulk revocation. |
| Account security | `account_security` | GET | Own authenticator availability and enrollment state. |
| Recent verification | `step_up` | GET, POST | Own password and factor when enrolled. Generic rejected verification. |
| Authenticator setup | `factor_enroll` | GET, POST | Own live enrollment challenge. Setup key restricted to this screen. Successful enrollment returns one-time codes. |
| Recovery codes | `factor_codes` | POST → HTML | Own enrolled account after recent verification. New codes shown only on issuance. |
| Student profile | `my_profile` | GET | Own student record only. Identity fields and contact readout. |
| Contact editor | `contact` | GET, POST | Own record and allowed contact fields only. |
| Enrollments and grades | `my_enrollments`, `student_grades` | GET | Own enrollment or the compatible explicitly scoped student route. |
| Student transcript | `my_transcript` | GET | Own term-grouped record. Filtered, withdrawn, ungraded and no results. |
| Assigned courses | `courses` | GET | Lecturer's assigned offering list, filters and empty state. |
| Offering roster | `roster` | GET | Lecturer's assigned offering and scoped enrollments. |
| Edit grade | `edit_grade` | GET, POST | Lecturer's assigned active enrollment and current revision. Invalid, stale or denied changes preserve data. |
| Record grade | `new_grade` | GET, POST | Lecturer's assigned active enrollment. Existing grade conflict. |
| Grade history | `grade_history` | GET | Academic read policy, restricted to own or assigned scope where applicable. |
| Registrar student records | `students` | GET | Registrar search, pagination and record/transcript links. |
| Registrar record detail | `student_record` | GET | Registrar, scoped academic record with contact, enrollment controls and read-only grades. Added in V4-05. |
| Student creation | `create_student` | GET, POST | Registrar. Select eligible unlinked Student account. |
| Student record editor | `edit_student` | GET, POST | Registrar. Existing student identity and checked fields. |
| Registrar transcript | `registrar_transcript` | GET | Registrar. Academic read-only transcript. |
| Enrollment worklist | `enrollments` | GET | Registrar. Current and withdrawn enrollments. |
| Enrollment creation | `create_enrollment` | GET, POST | Registrar. Unique student and offering pair. |
| Enrollment status | `edit_enrollment` | GET, POST | Registrar. Withdrawal reason and history retention. |
| CSV upload | `enrollment_upload` | GET, POST | Registrar. Validated bounded upload and resume entry. |
| CSV review/receipt | `enrollment_preview` | GET, POST | Recorder must own the valid preview and have active Registrar role. Confirm uses recent verification and revalidates. |
| Grade register | `registrar_grades` | GET | Registrar read-only grade view. |
| Audit history | `audit_log` | GET | Auditor. UTC filters, request correlation and bounded pagination. |
| Security activity | `audit_indicators` | GET | Auditor. Approved aggregates within the displayed UTC timeframe. |
| Audit event detail | `audit_detail` | GET | Auditor. Safe typed metadata and related request events. |
| Access policy | `policy` | GET | Auditor. Read-only explanations and permissions. |
| Account directory | `accounts` | GET | System Administrator. Authorized metadata and status and role entry points. |
| Account detail | `account_detail` | GET | System Administrator. Account status and assigned roles. Added in V4-06. |
| Account creation | `create_account` | GET, POST | System Administrator. Explicit fields and existing password policy. |
| Disable or re-enable account | `disable_account`, `enable_account` | GET, POST | System Administrator, other account. Explicit confirmation and old session invalidation. |
| Manage roles | `manage_roles` | GET, POST | System Administrator, other account. Current policy checks and scope changes. |
| Error surfaces | `handler400`, `handler403`, `handler404`, `handler500`, CSRF view | Error response | Generic error, scoped denial, unavailable record and standalone server error. |

| Other endpoint or surface | Classification |
|---|---|
| `logout`, `revoke_session`, `factor_start`, `factor_disable` | POST actions with redirects. Validate CSRF and scope. |
| `transcript_export`, `roster_export`, `import_template` | CSV responses. Check active role, filtered scope where applicable and cache directives. |
| `health_live`, `health_ready` | Bounded operational JSON. No browser workspace. |
| `manage_catalog`, `manage_factor`, `recover_account`, `audit_checkpoint`, `prune_auth_state` | Trusted CLI. Deliberately outside the web navigation. |
