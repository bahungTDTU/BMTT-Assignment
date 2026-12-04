# ADR 0001 · Academic identity and grade history

**Status** Accepted for the local U3 implementation.

The existing `Course` row is the delivery identity used by enrollment, teaching and URLs. Replacing it with a new offering table would require moving those foreign keys and changing existing routes. U3 keeps that identity as the offering, adds its catalog and term references, and makes section codes unique within each catalog/term pair. The current titles are snapshots on offering rows. The legacy migration maps every existing course to a separate matching catalog entry and the reserved `LEGACY` term, with no invented dates. Nullable references retain compatibility for older test fixtures and integrations that create an unclassified course directly. Trusted setup classifies courses and provisions new terms and offerings.

Term lifecycle states are explicit operator-managed metadata. Enrollment and grading use the existing authorized enrollment and teaching rules. Closing a term preserves reads and history. The project would require approved academic policy before term labels impose additional restrictions on enrollment or grading.

Each current grade has a monotonically increasing revision number. An edit form submits the revision shown to the lecturer. After taking the existing enrollment lock and rechecking lecturer scope, the server rejects a stale edit with HTTP 409. Current mark, append-only academic revision and success audit are written atomically. An existing grade starts with a labeled baseline snapshot, dated from its recorded update time. A baseline snapshot does not infer prior mark changes. Audit events contain metadata without the mark.

The transcript is a private print-friendly view over the existing authorized student enrollments, with withdrawn rows and pending grades retained. History uses the same grade scope as ordinary reads. Neither view grants academic access to Auditor or System Administrator.

Withdrawal and grade writes compete for the same enrollment row. A grade edit that holds and commits the lock first remains in history after withdrawal. A withdrawal that commits first prevents a subsequent grade write. Registrar writes and trusted teaching changes also respect the account lock where the operation changes lecturer assignment or role eligibility.

Migration is additive. Capture old IDs, relationships, marks and audit records before applying it. Keep a separate synthetic comparison database and recover by restoring the pre-upgrade database and matching code if a rollback would discard new revision history.
