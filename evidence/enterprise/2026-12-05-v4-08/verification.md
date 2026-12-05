# V4-08 QA verification

Date 2026-12-05. Edge 158.0.4370.45 and axe-core 4.14.1 on the real loopback HTTPS staging stack. The main run covered 238 distinct screen/viewport combinations at 320, 390, 768, 1024 and 1440 with zero violations, incomplete results, whole-page overflow, uncaught page errors, static HTTP errors or external origins. [Main matrix](axe-screen-matrix.json)

The separate 50-pair E1 companion rerun produced zero violations and incomplete results. All 16 manual/browser assertions passed, including keyboard skip, contrast, linked error text, 320 reflow and browser Back after sign-out and role switch. The first invocation found an ambiguous contrast selector after adding the password visibility button. The corrected check targets the primary sign-in button. Physical devices and screen readers were outside this run. [Companion results](companion-accessibility.json)

Three final comparable HTTPS workloads each processed 392 requests with zero unexpected responses, 5xx or missing request IDs. A lazy term lookup was removed from the roster. Audit confirmation accounted for all 24 grade changes and both final revision counters. [Performance comparison](../../../docs/upgrade/v4/performance-comparison.md)

[Desktop sign-in](ui/signin-1440.png) · [Student](ui/student-overview-1440.png) · [Mobile transcript](ui/transcript-390.png) · [320 px menu](ui/workspace-drawer-320.png) · [Lecturer](ui/roster-390.png) · [Registrar](ui/import-preview-390.png) · [Auditor](ui/audit-history-390.png) · [Administrator](ui/admin-account-detail-1440.png) · [Account security](ui/security-390.png)
