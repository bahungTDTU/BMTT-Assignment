# R3 technical handoff verification

Date 2026-12-05. The neutral review candidate is intended for local technical review. Its R2-tested payload is identified by the [95-file SHA-256 manifest](../2026-12-05-v3-r2/runtime-sha256.json). [Clean-source R2 verification](../2026-12-05-v3-r2/verification.md)

## Report and dossier

- The rebuilt [report](../../../report.pdf) has eight A4 pages, with the expected page sequence, page numbers and text bounds. The threat and permission tables fit within their respective pages after adjusting table spacing. The group identifiers and actual contributions are expressly pending. [Pages 1–4](report-pages-1-4.png) · [Pages 5–8](report-pages-5-8.png)
- The ERD, four sequence diagrams, the identity/import state chart and the DFD rendered successfully with Mermaid CLI 12.2.0 using Edge. The report data flow also has a separately rendered overview. [System design](../../../docs/upgrade/system-design.md) · [DFD](../../../docs/diagrams/system-flow.png)
- The [V3 handoff](../../../docs/upgrade/v3/handoff.md) maps requirements, risks, policy, verification, operator procedures and release scope. The [7:55 recording outline](../../../docs/demo-script.md) gives the action order for the eventual team recording.

## Review archive and submission

The review archive uses the neutral `URS_V3_REVIEW/` root. The separate output receipt records the archive SHA-256, file count, report size, CRC and independent equality checks against the R2 runtime manifest. The package includes a contribution template and a pending video link field. Official IDs, genuine contribution PDFs, accessible video and hosted CI are pending. T04 has exact assignment coverage. T18 and T19 retain partial literal coverage after the project owner accepted their defensive verification for engineering progression. [Release gates](../../../docs/upgrade/release-checklist.md)
