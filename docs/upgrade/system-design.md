# URS requirements and design

URS is a local university records portal for the Information Security assignment. The five roles, server-side record scope, append-only runtime audit and reproducible test evidence are acceptance requirements. Synthetic workspaces are the supported demonstration environment. Official transcripts, public deployment, external identity, external audit storage and live academic records are outside the verified scope.

## Functional and quality requirements

| Stakeholder and goal | System behavior | Acceptance evidence |
|---|---|---|
| Student reads and maintains their own records | Show the linked profile, contact form, enrollment and private unofficial transcript. Keep withdrawn marks visible within scope. | T06, T07, T37, T42 and E-ACA-07 |
| Lecturer maintains marks | List assigned offerings, scope roster and grade views, validate scores, record one current grade and append revisions. Prevent stale writes and writes after withdrawal. | T09-T11, T21, T28, T35, T39 and E-ACA-04–06 |
| Registrar operates the academic register | Link eligible accounts, edit records, create enrollments, withdraw or reactivate and read grades. | T12, T13, T41, T42 and E-ACA-02–03 |
| Security Auditor reviews events and policy | Filter the timeline by actor, UTC dates, event, result or request UUID; open metadata detail and inspect the role matrix. | T14, T15, T36, T43 and E-AUD-05/07 |
| Administrator manages account access | Create accounts, assign memberships to other accounts and revoke access through disable. Multiple memberships remain isolated until explicit role selection. | T16, T17, T23-T27 and T48 |
| Trusted operator manages service state | Provision terms and offerings, update teaching assignments, recover enabled accounts, migrate and restore. | T53, E-ACA-01, E-ID-10 and U5 recovery |
| Local service remains testable | Enforce CSRF and generic errors, provide least-privilege DB access, verify restore and health, and measure paging, accessibility and latency from actual staging. | T22, T25, T32, T33, U5 and U6 |

An enrollment is unique within a student/offering pair. A grade is unique within an enrollment and ranges from 0 to 10. Academic terms model scheduling metadata. A withdrawal governs eligibility for subsequent grade writes. The operator can reassign teaching scope. The PostgreSQL connection is shared by application requests, while server-side selectors enforce individual record scope.

## Components and boundaries

| Component | Responsibility |
|---|---|
| Nginx and Gunicorn | Local TLS, proxy headers, request limits and Unix socket transport in staging |
| Django `http`, `policy` and `session_lifecycle` | Session, active-role and account checks, explicit role actions, object selectors and protected response behavior |
| Django `views`, `forms` and templates | Academic and identity workflows, visible validation, filtered workspaces and safe encoding |
| PostgreSQL | Relationship and integrity constraints, durable sessions, current grades, revision history, and audit events |
| Trusted setup and operations commands | Canonical migrations and grants, catalog changes, account recovery, archive restore and maintenance |

[Rendered data-flow diagram](../diagrams/system-flow.png) · [Editable data-flow diagram](../diagrams/system-flow.mmd) · [Deployment and operations](operations-runbook.md)

## Entity relationships

```mermaid
erDiagram
    USER ||--o| STUDENT : owns
    USER ||--o{ MEMBERSHIP : holds
    ROLE_DEFINITION ||--o{ MEMBERSHIP : defines
    USER ||--o{ TEACHING : assigned
    COURSE ||--o{ TEACHING : receives
    CATALOG_COURSE o|--o{ COURSE : classifies
    ACADEMIC_TERM o|--o{ COURSE : schedules
    STUDENT ||--o{ ENROLLMENT : registers
    COURSE ||--o{ ENROLLMENT : enrolls
    ENROLLMENT ||--o| GRADE : receives
    GRADE ||--o{ GRADE_REVISION : records
    USER ||--o{ GRADE_REVISION : authors
    USER o|--o{ AUDIT : performs
```

| Model group | Keys, constraints and visibility |
|---|---|
| `User`, `RoleDefinition`, `Membership` | Unique username and user/role pair; password hash and validity counter stay on the server. Authorized application views show account or membership metadata. |
| `Student`, `Enrollment`, `Teaching` | Unique student code, immutable user/profile link, unique student/offering and lecturer/offering pairs. Access follows Registrar scope, student ownership or teaching assignment. |
| `AcademicTerm`, `CatalogCourse`, `Course` | Unique codes, paired catalog/term references and unique catalog/term/section offerings. Trusted setup handles provisioning. Legacy data retains its stable course ID. |
| `Grade`, `GradeRevision` | One current grade per enrollment, ordered unique revision numbers and 0–10 bounds. Visibility follows academic scope. Runtime may append grade revisions. |
| `Audit`, Django sessions, `LoginAttemptWindow` | Audit has an ordered timeline and a nullable request UUID. Events use metadata-only application views. Sessions and quota bucket contents stay on the server. |

The canonical table and index definitions are in the Django migrations, with a PostgreSQL review snapshot in [schema.sql](../../database/schema.sql).

## Key sequences

```mermaid
sequenceDiagram
    actor User
    participant App as Django
    participant DB as PostgreSQL
    User->>App: Sign in with CSRF token
    App->>DB: Check quota, enabled account and password hash
    App->>DB: Rotate saved session, record login event
    User->>App: Select one role when several are assigned
    App->>DB: Check membership, rotate session, record selection
    App-->>User: Authorized workspace
    User->>App: Reopen a protected view after account or role change
    App->>DB: Recheck current account, session and membership
    App-->>User: Workspace, sign-in redirect or scoped denial
```

```mermaid
sequenceDiagram
    actor Registrar
    actor Lecturer
    participant App as Django
    participant DB as PostgreSQL
    Registrar->>App: Create enrollment
    App->>DB: Verify role, save enrollment and audit
    Lecturer->>App: Load assigned roster and grade revision
    Lecturer->>App: Submit revised score with displayed revision
    App->>DB: Lock account and active enrollment, recheck role and revision
    alt Authorized and current revision
        App->>DB: Commit grade, revision and event
        App-->>Lecturer: Return to roster
    else Denied, withdrawn or stale
        App->>DB: Roll back write, append controlled denial
        App-->>Lecturer: Scoped error or conflict
    end
```
