# URS Enterprise 4.0 release notes

Local review candidate, 5 December 2026. The [runtime manifest](../../../evidence/enterprise/2026-12-05-v4-09/runtime-sha256.json) binds 117 executable inputs to the qualification runs.

- Five role workspaces share responsive navigation, labeled forms, status messages and scroll regions for dense tables. Sign-in, verification and error pages use the same design language.
- Students can follow real workspace totals into filtered enrollments and see transcript export scope. Lecturers keep roster context when revising a grade and can reopen the winning revision after an edit conflict.
- Registrars can inspect a student's academic record, filter enrollments and discard an owned CSV preview. Auditor indicators, event metadata and integrity scope are easier to inspect. Administrators can open an account page with its actual status and memberships.
- Sensitive changes still require server authorization and the existing verification and CSRF controls. Session verification returns to an approved page for separate confirmation. The redesign uses same-origin CSS and JavaScript and no new database migrations or grants.

Use the same generated environment and volume for an in-place local upgrade. Back up using the [operations runbook](../operations-runbook.md) before replacing the application source. Rolling back a UI release uses the previously qualified image and its configuration. Durable writes users made after the upgrade remain in PostgreSQL. Restore only into a fresh isolated target with the correct external keys, and never reset a populated volume for rollback.

Both local regression suites passed 150/150 and the V3 in-place data and independent restore checks passed. The hosted Compose and staging jobs passed on the published V4 implementation SHA. See the [release gates](release-gates.md) for the exact commit, measurements and limits. Literal T18/T19 and actual team identifiers, verified contributions and the recorded video remain outstanding for submission. Accessibility evidence covers browser viewports, axe and manual checks. Institution-wide testing, physical devices and screen readers remain outside the measured scope.

## Final assignment closure · 2026-12-05

T54–T55 verified literal T18 and T56–T57 verified literal T19 for the assignment. This closes the earlier literal coverage gap. Official team identifiers, genuine contribution PDFs and an accessible recording are pending. The final Compose/Chromium suite recorded 158 collected, 158 passed, 0 failed, 0 skipped. [Final verification](../../../evidence/final/2026-12-05/verification.md)
