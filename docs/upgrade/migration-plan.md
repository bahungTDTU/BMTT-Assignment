# Migration and compatibility

Django migrations are canonical. The generated [schema snapshot](../../database/schema.sql) is for inspection. [Seed SQL](../../database/seed-data.sql) contains synthetic fixtures. The trusted PostgreSQL identity applies schema changes and documented grants.

## Baseline

The baseline migration graph ends at `urs.0002_account_lifecycle`. Existing verification installed `d78f351` into a synthetic database, upgraded through `0002`, compared record counts and grade values, and repeated setup successfully. [Historical upgrade evidence](../../evidence/test-results/upgrade-compatibility.txt)

## Gate for a schema change

1. Use a separate Compose project or a verified local disposable database. Install the known pre-change version, seed only synthetic data, and save a comparison of relationships and academic values.
2. Apply additive migrations and backfill using the trusted owner. Update setup, SQL artifacts and the scoped policy in the same stage.
3. Validate a fresh database and the upgraded database using the runtime role. Compare IDs, foreign keys, enrollments, marks and audit state. Repeat setup and record its behavior.
4. For destructive or forward-only changes, rehearse recovery from an isolated backup before release. Document the restore point and exact environment. Keep any real backups outside the repository.

U0–U2 used the baseline schema. U3 migration `0003_academic_history` adds catalog and term references to existing course deliveries, withdrawal metadata and grade revisions. Every historical offering keeps its primary key and gets a matching catalog row in the undated legacy term. Every historical grade gets one baseline revision from its last recorded state. U4 migrations `0004_identity_audit` and `0005_catalog_audit` preserve older audit data and extend allowed event codes. The first adds a nullable request UUID and an ordered timeline index.

Plan for users to sign in again when adopting U4. Sessions issued before this change lack the timestamps enforced by the new application. Retain a pre-upgrade backup and compatible source revision for rollback. Restoring an earlier backup will discard writes made after that backup. U5 verified an isolated PostgreSQL archive restore with the current migrations, including audit records and recreated runtime grants. See the [U3 and U4 compatibility checks](../../evidence/enterprise/README.md#u3) and the [U5 recovery drill](../../evidence/enterprise/README.md#u5).
