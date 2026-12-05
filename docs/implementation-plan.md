# Implementation plan

This table records the original implementation plan. The [current ledger](upgrade/progress.md) contains the continuation state and confirmed technology assumption.

| Phase | Acceptance criteria | Status |
|---|---|---|
| Discovery | Check source requirements, workspace, remote, and stack approval | Workspace inspected. Approval pending. |
| Design | Threat table, data flow, role matrix, checks and transaction semantics | Documented in the report and design files |
| Foundation | Separate PostgreSQL setup and runtime principals, schema and seed | Setup and rerun executed natively on PostgreSQL 16.14 |
| Authentication and records | Framework sessions and five role workflows with scoped reads and writes | Implemented, tested via HTTP and selected browser flows |
| Audit and tests | Verify grant restrictions, use-case results and browser evidence | See current native and Compose runs in the evidence index. |
| Hardening and acceptance | Login limits, password and account lifecycle, searchable lists, full browser role flow, release checks | Implemented with PostgreSQL migration, repeatable acceptance flow and CI workflow |
| Report and release | Export report and document team inputs | Report ready for review. Team details, contribution PDFs, approval and video remain pending. |
