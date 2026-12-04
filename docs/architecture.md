# Security architecture

[Data-flow diagram](diagrams/system-flow.png) · [Editable diagram](diagrams/system-flow.mmd)

1. A browser submits credentials through a CSRF-protected form. Django checks the stored Argon2id hash, rotates the session identifier and uses an opaque cookie referencing a PostgreSQL session row. The assignment demo uses loopback HTTP. Local staging uses Nginx HTTPS and a Unix socket to Gunicorn.
2. Protected domain views resolve the account, session lifetime and current membership before checking a named permission. Academic queries apply ownership or course assignment as SQL predicates. Write transactions lock the acting account and then the relevant resource where its state determines authorization.
3. The web process runs as `urs_app`. The trusted login `urs_owner` runs migrations, grants and initial fixtures through a separate process. The auditor can read application audit history and policy configuration through read-only routes.
4. A successful grade, account or role update and its event use one transaction. A policy rejection exits the write transaction before the audit service records the denial. Logout records the event and removes the server session in one transaction.

## Data model

`User` has zero or one `Student` profile and zero or more `Membership` rows. Each membership points at one provisioned `RoleDefinition`. `Course` is the offering identity used by `Teaching` and `Enrollment`. A scheduled offering refers to a catalog entry and term. Each enrollment can have one `Grade` and that grade can have multiple `GradeRevision` rows. `Audit` stores typed security events with an optional actor and request UUID. Django stores session state and an application guard enforces idle and absolute time limits.

Student sign-in reads the existing profile relationship. An administrator assigns Student first, then a registrar provisions the student profile. The profile link is immutable through the UI and runtime DB grants. Course and teaching lookups remain read-only on the web connection. The trusted `manage_catalog` command can maintain a course and its assignments. It takes the lecturer's account lock when changing an assignment so it serializes with that lecturer's writes. Withdrawn enrollments and their grades stay visible within normal read scopes.

## Architecture decision

The modular monolith keeps policy, academic updates and audit inserts near each other. One PostgreSQL transaction can protect a sensitive change and its corresponding audit event. Nginx and Gunicorn form a separate runtime boundary for HTTPS and request handling, and migration and recovery use a separate owner process. Revisit service separation only after measuring an operational need. [System design and data model](upgrade/system-design.md) · [Operations runbook](upgrade/operations-runbook.md)
