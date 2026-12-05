# V4-07 all-route workflow review

Date 2026-12-05. Working tree based on `43ac059`. AST inspection found 50 named routes and no missing names in the inventory. Forty-one routes render HTML directly or return a receipt or recovery view. Nine are JSON, CSV or redirect-only actions. Framework error surfaces are tracked separately.

- Added validated filter-state propagation, roster search/page return on grade editing and history, and a curated audit filter disclosure. Query keys outside the applicable form are removed from generated pagination and export URLs. Context links are built from named routes and validated fields.
- Browser visited 143 screen/viewport pairs at 320, 390 and 1440 and the five-role Edge smoke passed. Wide audit, roster and account tables scroll inside the named region with a visible cue at narrow widths. Stage-specific photos also cover new grade, enable account, and enrollment status.
- Both full suites initially passed 149 and identified one compatibility assertion for the Auditor period key. Restored the exact context value while putting the UTC caption in the template. All 15 affected tests then passed on Windows and Compose. A final full candidate regression is required in V4-09.
- Literal T18/T19 are still partial. This stage added no migration, grants or role permission changes.

[Audit worklist](ui/audit-history-390.png) · [Roster](ui/roster-390.png) · [Account table at 320 px](ui/accounts-320.png) · [Record grade](ui/grade-create-390.png) · [Enrollment status](ui/enrollment-status-390.png) · [Re-enable account](ui/enable-account-390.png)
