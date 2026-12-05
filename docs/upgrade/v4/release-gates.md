# URS 4.0 release gates

5 December 2026. Local candidate based on `43ac059ab738da2eeaac96e5c4245554d0eef045` on `upgrade/urs-enterprise`. The [runtime/test manifest](../../../evidence/enterprise/2026-12-05-v4-09/runtime-sha256.json) has SHA-256 `7f530828447d4fac3fd8afdc372917bdd5233c800126270e2220ad38e6041134`. This binds the gate results to the tested input bytes. The final review ZIP has its own detached SHA-256 and receipt.

| Gate | Status | Scope, evidence and remaining action |
|---|---|---|
| V4-G01 | PASS | Baseline `dcc1726` and docs HEAD reconciled, 134 tests rerun, historical artifacts and pre-existing status file preserved. [Baseline](../../../evidence/enterprise/2026-12-05-v4-00/verification.md) |
| V4-G02 | PARTIAL | All 134 historical cases and the original 89-case floor preserved. Exact T04 passed, accepted defensive T18/T19 passed, literal T18/T19 remain open. [Assignment mapping](../../traceability.md) |
| V4-G03 | PASS | 50 named routes reconciled, with 41 HTML entries/actions and nine CSV, JSON or redirect-only routes. [Inventory](route-inventory.md) |
| V4-G04 | PASS | Responsive shell and five real role workflows. [Visual evidence](screenshot-atlas.md) · [Role smoke](../../../evidence/enterprise/2026-12-05-v4-09/verification.md) |
| V4-G05 | PASS in scope | 238 axe/viewport pairs and 16 companion behavioral and manual checks, plus five-role keyboard check at 375 px. Screen-reader and physical-device assessment open. [QA](../../../evidence/enterprise/2026-12-05-v4-08/verification.md) |
| V4-G06 | PASS in scope | Before/after desktop and mobile, tablet evidence and rare states. [Visual evidence](screenshot-atlas.md) |
| V4-G07 | PASS | Role and record scope, MFA, sessions, audit, CSV and conflicts passed in exact extracted candidate. [Regression](../../../evidence/enterprise/2026-12-05-v4-09/native-junit.xml) |
| V4-G08 | PASS | Live PostgreSQL grants, append-only audit and revisions and no unintended migration/grant drift. [Qualification](../../../evidence/enterprise/2026-12-05-v4-09/verification.md) |
| V4-G09 | PASS in scope | Three paired trials, all 24 grade writes audited. Warmed server p95 improved locally. Client p95 was close to baseline and measured median throughput was lower. [Exact comparison](performance-comparison.md) |
| V4-G10 | PASS | Clean extraction: 150/150 Windows/Edge and 150/150 Compose/Chromium, five-role browser checks. [Qualification](../../../evidence/enterprise/2026-12-05-v4-09/verification.md) |
| V4-G11 | PASS | Two healthy demo containers, three staging services, trusted setup, safe HTTP and actual readiness/outage recovery. [Qualification](../../../evidence/enterprise/2026-12-05-v4-09/verification.md) |
| V4-G12 | PASS | Exact V3 in-place data/history/MFA/session/preview continuity, 15 restored fingerprints, grants, independent checkpoint and authenticators. [Qualification](../../../evidence/enterprise/2026-12-05-v4-09/verification.md) |
| V4-G13 | PASS in reviewed scope | Archive secret and asset review, no new third-party frontend assets, Python advisory check and three successful Critical/High scans with SPDX receipts. Full transitive license policy assessment remains open. [Image and SBOM receipts](../../../evidence/enterprise/2026-12-05-v4-09/image-and-sbom-receipts.json) |
| V4-G14 | PASS | Exact implementation SHA `8ad7c7c892541373b95d2ba518e38cd35b755e9d`, push run 47515956751, attempt 1. Both `compose` and `staging` concluded success. [GitHub Actions](https://github.com/bahungTDTU/BMTT-Assignment/actions/runs/47515956751) · [Recorded scope](../progress.md#v4-github-verification--2026-12-05) |
| V4-G15 | PASS locally | Reviewed eight A4 pages, diagrams, product dossier, evidence and screenshot atlas. [Report](../../../report.pdf) · [Handoff](handoff.md) |
| V4-G16 | PASS locally | The assembled review ZIP passed exact runtime comparison, fresh extraction and five-role demo smoke. See the detached receipt for the final ZIP and PDF checksums. [Final verification](../../../evidence/enterprise/2026-12-05-v4-10/verification.md) |
| V4-G17 | BLOCKED | Team to confirm official identifiers, three real individual statements and the accessible recording within eight minutes. Exact academic T18/T19 gaps are tracked in V4-G02. [Original deliverables](../../traceability.md) |

## Final assignment closure · 2026-12-05

V4-G02 is **VERIFIED** for assignment coverage. T54–T55 passed for literal T18 and T56–T57 passed for literal T19. V4-G17 still requires official identifiers, genuine contribution statements and an accessible recording. The final Compose/Chromium suite recorded 158 collected, 158 passed, 0 failed, 0 skipped. [Final verification](../../../evidence/final/2026-12-05/verification.md)
