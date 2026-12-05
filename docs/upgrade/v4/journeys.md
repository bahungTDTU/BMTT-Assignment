# Role journey acceptance

All journeys run on isolated synthetic accounts. Route IDs and authorization are in the [route inventory](route-inventory.md). The [workspace capture runner](../../../scripts/capture_workspaces.py) visits the baseline destinations and the normal [five-role smoke](../../../scripts/smoke_demo.py) verifies persistent changes.

| Role | Task to verify |
|---|---|
| Student | Filter transcript and compare CSV, edit own contact after invalid input, inspect own sessions, use small-screen navigation. |
| Lecturer | Filter assigned offering/roster, save one grade, verify revision and audit, reconcile stale editor, export the allowed roster. |
| Registrar | Find and edit records, create/withdraw enrollment, retain history, validate CSV and commit once. |
| Auditor | Use UTC event filters, view correlated events, interpret indicators and understand independently verified scope. |
| Administrator | Create account, review or change role, suspend/re-enable and verify old session remains invalid. |
| Shared security | Log in with keyboard, select a role, verify MFA, manage own sessions, sign out and inspect browser Back behavior. |
