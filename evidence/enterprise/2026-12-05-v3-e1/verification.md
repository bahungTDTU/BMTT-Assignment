# E1 local product and accessibility verification

Date 2026-12-05. Product work uses the existing Django templates and local stylesheet on `upgrade/urs-enterprise`, entry HEAD `51253ae`, with local V3 changes. No migration or grant changes. Lecturer term choices come from assigned offerings. Student transcript choices and the related download come from the owner's filtered enrollments. The roster summary queries the authorized offering, independently of the visible search page. Registrar can resume their own pending preview.

Windows/Edge and Linux Compose/Chromium each passed 134/134, with no failures or skips. The full command for Windows was `python -m pytest -v --tb=line --junitxml=.local/v3-e1-native.xml`. The Compose test service ran pytest against current source, tests and SQL mounted read-only. Checks included cross-term scoping, visible counts and CSV consistency.

`scripts/audit_staging_accessibility.py` ran against synthetic HTTPS staging `urs-stage-v3-e1` with Edge 158.0.4370.45 and axe-core 4.14.1. All 50 desktop/mobile screen pairs had zero automated violations and zero page-level horizontal overflow. All 16 manual companion checks passed, including keyboard focus, contrast, responsive bounds and protected browser history. Axe returned two incomplete `th-has-data-cells` evaluations on the grouped transcript, one per viewport. The term header was visually reviewed and uses `scope="rowgroup"` within the same `tbody` as its records. Physical devices and screen readers were outside this check.

| Reviewed capture | Screen |
|---|---|
| [Desktop roster](roster-1440.png) | Assigned offering, scoped totals, roster search and authorized row actions |
| [Mobile transcript](transcript-390.png) | Term filtering, grouped study history and scoped CSV |
| [Mobile Registrar preview](enrollment-preview-390.png) | An explicit preview and confirmation on a synthetic enrollment |
| [Desktop Auditor indicators](security-activity-1440.png) | Read-only event counts, threshold context and filtered history links |
