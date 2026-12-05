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
| URS-V3-F01 · Self-service account assurance | An enrolled account completes MFA before accepting a session. The account holder can revoke other sessions and re-verify sensitive actions. | E3-ID-01–14 and the R2 restore |
| URS-V3-F02 · Audit integrity evidence | Auditor views UTC signals and linked event metadata. Trusted operators sign bounded row snapshots and can verify restored rows from an independent receipt. | E3-AUD-01–06 |
| URS-V3-F03 · Bounded exchange | Export only the currently allowed transcript or assigned roster. Registrar previews and confirms a create-only enrollment batch. | E3-XCH and E3-UX suites |
| URS-V3-Q01 · Accessibility and recovery | Key workflows are operable at assessed widths. Private restores preserve academic and durable identity state. | E1 browser review and R2 dual restore |
| URS-V3-Q02 · Observable workload | Bounded requests, logs and service probes with independently checked grade outcomes. | E2 workload and controlled DB outage |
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
    USER ||--o{ TRACKED_SESSION : owns
    USER ||--o| TOTP_FACTOR : enrolls
    TOTP_FACTOR ||--o{ RECOVERY_CODE : issues
    USER ||--o{ IDENTITY_CHALLENGE : requests
    USER ||--o| ENROLLMENT_PREVIEW : stages
```

| Model group | Keys, constraints and visibility |
|---|---|
| `User`, `RoleDefinition`, `Membership` | Unique username and user/role pair; password hash and validity counter stay on the server. Authorized application views show account or membership metadata. |
| `Student`, `Enrollment`, `Teaching` | Unique student code, immutable user/profile link, unique student/offering and lecturer/offering pairs. Access follows Registrar scope, student ownership or teaching assignment. |
| `AcademicTerm`, `CatalogCourse`, `Course` | Unique codes, paired catalog/term references and unique catalog/term/section offerings. Trusted setup handles provisioning. Legacy data retains its stable course ID. |
| `Grade`, `GradeRevision` | One current grade per enrollment, ordered unique revision numbers and 0–10 bounds. Visibility follows academic scope. Runtime may append grade revisions. |
| `Audit`, Django sessions, `LoginAttemptWindow` | Audit has an ordered timeline and a nullable request UUID. Events use metadata-only application views. Sessions and quota bucket contents stay on the server. |

Identity records bind the tracked session, factor and pending challenge to a user. A factor has a unique user, encrypted secret and last accepted time step. A recovery code has a selector and Argon2 verifier. The private enrollment preview holds fixed resolved IDs and corresponding exact codes with an expiry. Independent audit checkpoints are signed artifacts outside the PostgreSQL schema.

The canonical table and index definitions are in the Django migrations, with a PostgreSQL review snapshot in [schema.sql](../../database/schema.sql).

## Sign-in and MFA

~~~mermaid
sequenceDiagram
    actor User
    participant App as Django
    participant DB as PostgreSQL
    User->>App: Submit password and CSRF token
    App->>DB: Check quota, enabled account and password
    alt Enrolled
        App->>DB: Create short-lived challenge bound to session
        App-->>User: Ask for TOTP or recovery code
        User->>App: Submit verification and CSRF token
        App->>DB: Lock account, enforce attempts, consume code once
    end
    Note over App,DB: Only a successful completion creates an authenticated session
    App->>DB: Rotate session and record login
    App-->>User: Choose assigned role or open workspace
~~~

## Grade edit and withdrawal

~~~mermaid
sequenceDiagram
    actor Registrar
    actor Lecturer
    participant App as Django
    participant DB as PostgreSQL
    Lecturer->>App: Submit score and displayed revision
    Registrar->>App: Submit withdrawal with reason
    App->>DB: Check each acting account and lock the same enrollment
    alt Withdrawal locks first
        App->>DB: Withdraw and audit, retain prior mark
        App-->>Lecturer: Reject because enrollment is withdrawn
    else Grade edit locks first with current revision
        App->>DB: Update mark, append revision and audit atomically
        App->>DB: Withdraw and audit, retain new mark
    end
    Note over App,DB: A stale grade revision returns a conflict
~~~

## Enrollment CSV

~~~mermaid
sequenceDiagram
    actor Registrar
    participant App as Django
    participant DB as PostgreSQL
    Registrar->>App: Upload bounded CSV
    App->>DB: Resolve references and replace private preview
    App-->>Registrar: Show preview for ten minutes
    Registrar->>App: Confirm with current role, assurance and CSRF
    App->>DB: Hold account lock, re-resolve and lock students
    alt Same references and no existing pairs
        App->>DB: Insert enrollments and audit, then consume preview
        App-->>Registrar: Return committed count
    else Stale, unavailable or conflicting
        App-->>Registrar: Return scoped error and leave records intact
    end
~~~

## Checkpoint and restore

~~~mermaid
sequenceDiagram
    actor Operator
    participant DB as Source DB
    participant Store as Separate custody
    participant Target as Isolated restored DB
    Operator->>DB: Read bounded repeatable-read snapshot
    Operator->>Store: Retain signed row hashes, independent trust key and expected ID
    Operator->>DB: Back up durable records and checksum archive
    Operator->>Target: Restore archive, run setup and apply grants
    Store-->>Operator: Supply independent public key and receipt
    Operator->>Target: Check covered row hashes and classify uncovered rows
    Note over Operator,Target: Provision historical MFA keys separately before testing sign-in
~~~

## Workflow lifecycles

V4 keeps these component, trust and data boundaries. The active Django role controls which navigation, tasks and rows the server renders. Same-origin CSS and JavaScript enhance the server-rendered shell and focus behavior. Account and academic detail routes reuse the existing action policy. Sensitive writes still require POST, CSRF, and recent role-bound verification where applicable. [V4 implementation decision](v4/adr/0001-server-rendered-design-system.md)

~~~mermaid
stateDiagram-v2
    state "Sign-in" as Identity {
        [*] --> Anonymous
        Anonymous --> PendingFactor : password accepted and enrolled
        Anonymous --> SignedIn : password accepted and unenrolled
        PendingFactor --> PendingFactor : rejected code with attempts left
        PendingFactor --> Anonymous : expired or attempts exhausted
        PendingFactor --> SignedIn : verified and consumed
        SignedIn --> Anonymous : logout, revocation or expiry
    }
    state "Enrollment preview" as Preview {
        [*] --> Empty
        Empty --> Pending : valid upload
        Pending --> Pending : replaced by valid upload
        Pending --> Empty : expires or authorization invalidates
        Pending --> Committed : atomic commit consumes preview
        Committed --> Empty
    }
~~~

### Switching roles and revoking sessions

![Role selection and session revocation sequence](../diagrams/role-session.png)

The selected role changes the workspace after the server rechecks the account and memberships. Verification is cleared for the new role. Session revocation rechecks the user's own scope. If the user needs to verify again, Django returns to the sessions page and the user confirms separately. [Mermaid source](../diagrams/role-session.mmd)
