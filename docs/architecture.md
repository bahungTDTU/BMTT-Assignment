# Security architecture

[Data-flow diagram](diagrams/system-flow.png) · [Editable diagram](diagrams/system-flow.mmd)

1. A browser submits credentials through a CSRF-protected form. Django checks the stored Argon2id hash, rotates the session identifier and uses an opaque cookie referencing a PostgreSQL session row. Local HTTP is restricted to loopback.
2. Every protected view resolves the current account and role membership before checking a named permission. Academic queries apply ownership or course assignment as SQL predicates. Write transactions lock the acting account and then the relevant resource where its state determines authorization.
3. The web process runs as `urs_app`. The trusted login `urs_owner` runs migrations, grants and initial fixtures through a separate process. The auditor can read application audit history and policy configuration through read-only routes.
4. A successful grade, account or role update and its event use one transaction. A policy rejection exits the write transaction before the audit service records the denial. Logout deletes the server-side session before appending the event.

## Data model

`User` has zero or one `Student` profile and zero or more `Membership` rows. Each membership points at one provisioned `RoleDefinition`. `Teaching` links a lecturer account to a course. `Enrollment` joins a student and course with a status and can have one `Grade`. `Audit` holds typed security events with an optional actor foreign key, fixed reason codes and UTC timestamps. Django owns session serialization and expiration.

Student sign-in reads the existing profile relationship. An administrator assigns Student first, then a registrar provisions the student profile. The profile link is immutable through the UI and runtime DB grants. Course and teaching lookups remain read-only on the web connection. The trusted `manage_catalog` command can maintain a course and its assignments. It takes the lecturer's account lock when changing an assignment so it serializes with that lecturer's writes. Withdrawn enrollments and their grades stay visible within normal read scopes.
