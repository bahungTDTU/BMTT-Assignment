# Database security

The trusted `urs_owner` principal runs `setup_urs`, which configures `urs_app`, runs Django migrations, applies `database/permissions.sql`, and optionally seeds a fresh demo. The web process receives only `urs_app` credentials. The local bootstrap account can provision roles and owns migrated tables.

| Resource | Web runtime privilege |
|---|---|
| Accounts | SELECT and INSERT, UPDATE limited to password, last login, active status and session validity counter |
| Role catalog, courses, teaching assignments | SELECT |
| Role memberships | SELECT, INSERT, DELETE |
| Profiles | SELECT and INSERT, UPDATE on academic and contact fields. Profile account link is immutable. |
| Enrollments | SELECT and INSERT, UPDATE on status |
| Grades | SELECT and INSERT, UPDATE on score/timestamp/updater |
| Sessions | SELECT, INSERT, UPDATE, DELETE |
| Login quota windows | SELECT, INSERT and UPDATE of the attempt counter |
| Migration metadata | SELECT for development server startup check |
| Audit history | SELECT and INSERT |
| Referenced ID sequences | USAGE on sequences needed for inserts |

The runtime role has database CONNECT and schema USAGE. It has no owner membership, schema creation, temporary table creation, audit mutation grant or owner-level privilege. Constraints enforce one membership per role, one profile per account, one enrollment per student and course, one grade per enrollment, recognized statuses and a score in the interval [0, 10]. The test suite also reads grant metadata through an authenticated runtime connection.

The `schema.sql` file is a reference snapshot exported from a migrated PostgreSQL 16 database, with ownership and grants omitted. Apply migrations to build a runnable database. `seed-data.sql` contains synthetic records with unusable password markers. Setup hashes each new demo account's password with Django after the seed runs. All five application roles connect through the web identity, so record-level access decisions are enforced by the application.

Login quotas are stored as keyed digests of the immediate connection source, username scope and window, with counters and expiration. PostgreSQL row locks make reservation atomic. The app returns a generic HTTP 429 and Retry-After after eight attempts per source and username or 48 total attempts per source in a five-minute window. It uses the connection address directly. Deployments behind a shared proxy need a trusted upstream quota policy and distinct client attribution at that boundary.
