# ADR 0004. Independent audit checkpoints

The application keeps PostgreSQL SELECT/INSERT-only privileges for audit and grade history. A trusted operator can create a detached Ed25519 checkpoint without changing an audit row, writing a per-request hash chain or giving the web runtime a signing key. The Auditor web role has read access to existing audit metadata and aggregate activity. Signing and verification are CLI operations.

## Checkpoint contents and trust

Version 1 records the signing key fingerprint, UTC creation time and an ordered list of covered audit row IDs with SHA-256 digests. The row representation is a JSON array with fixed field order, explicit nulls, a UUID string or null for the request ID, and UTC timestamps at microsecond precision. The manifest is deterministic UTF-8-compatible ASCII JSON signed as a whole. It contains no raw event fields. Treat its row digests and counts as operational information and keep it outside publicly shared evidence by default.

The operator reads up to 150,000 rows in a PostgreSQL `REPEATABLE READ READ ONLY` transaction. Verification authenticates both the manifest and its expected receipt, then takes a new read-only snapshot. Changed or missing covered rows fail verification. Any row absent from the signed list is counted as uncheckpointed regardless of its ID. This distinguishes a late commit with a lower sequence number from a deleted or modified covered row. The database never provides the signing key, public-key trust anchor or expected receipt.

## Operator procedure

Generate an Ed25519 key with an operator-approved tool. Keep the private key outside source, images and database backups, with filesystem access restricted to the signing operator. Supply the public key separately to a verifier and record the printed checkpoint ID in an independent trusted location. The verifier uses both values to reject manifests signed by an unexpected key and previously valid but stale manifests.

```sh
python source/manage.py audit_checkpoint create /private/checkpoint.json --private-key /private/operator.pem
python source/manage.py audit_checkpoint verify /private/checkpoint.json --public-key /trusted/operator-public.pem --expected-id TRUSTED_CHECKPOINT_ID
```

Run creation with `urs_owner`. Verification needs a database connection with audit SELECT and no private key. Rotate by registering the new independently trusted public key and preserving the old public key, receipts and manifests for the coverage each could attest. After restore, verify against the independently selected checkpoint before using newer events as evidence. An uncheckpointed tail is expected when newer events are present. A failed signature, receipt mismatch, or changed or missing covered row returns a nonzero exit code. A snapshot beyond the supported bound fails without certifying an implied subset.

## Auditor activity

The Auditor's Security activity page shows approved event metadata counts in a rolling 24-hour window and daily totals over seven UTC calendar days. Thresholds are five failed sign-ins, three record or grade denials and eight account or role changes. Links preserve the category and window in Audit history. An event can show up to 20 other events from the same request context and link to the full filter. The table is the text alternative to the visual volume meter. There is no browser checkpoint editing or key upload.

Checkpoint coverage supports detection of changes to covered history. It cannot prevent a privileged mutation, establish that all actions were logged, protect the unsigned tail, or compensate for a compromised signer or trust store.

[Ed25519 signing reference](https://cryptography.io/en/stable/hazmat/primitives/asymmetric/ed25519/) · [PostgreSQL snapshot semantics](https://www.postgresql.org/docs/16/transaction-iso.html)
