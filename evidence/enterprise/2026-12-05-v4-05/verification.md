# V4-05 Registrar verification

Date 2026-12-05. Working tree based on `43ac059`. Added a scoped, read-only academic detail view, explicit enrollment-status filtering, workbench confirmations, and a discard action for the authorized owner's CSV preview. No model, migration or grant changes.

- 76 focused Windows tests passed in 36.74 s. The initial 75/76 run found a broad mobile navigation selector also matched the new overview tasks. Scoped the test to the intended navigation landmark while retaining the import and download assertions.
- 85 desktop/mobile Edge checks on the main synthetic demo plus 45 checks on a fresh, independent import demo had no whole-page overflow, page errors or external requests. The isolated walkthrough submitted an invalid file, reviewed a valid preview, discarded it, confirmed its old URL was unavailable, uploaded again and created exactly one enrollment. The worklist showed one matching row. Regression cases cover CSRF, owner scope, role/account invalidation, atomicity and unchanged grades.

[Registrar overview](ui/registrar-overview-1440.png) · [Mobile student worklist](ui/student-records-390.png) · [Student detail](ui/registrar-student-detail-1440.png) · [Mobile enrollments](ui/registrar-enrollments-390.png) · [Read-only grade register](ui/grade-register-1440.png) · [Invalid file](ui/import-error-390.png) · [Preview](ui/import-preview-1440.png) · [Actual import outcome](ui/import-result-390.png)
