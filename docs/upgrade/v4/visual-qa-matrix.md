# Visual QA matrix

The [V4-00 screen matrix](../../../evidence/enterprise/2026-12-05-v4-00/screen-matrix.json) captures 120 screen/viewport pairs on the live V3 demo. It is the before reference for the V4 role and shared states. [Before desktop](../../../evidence/enterprise/2026-12-05-v4-00/ui/before/desktop.png) · [Before mobile](../../../evidence/enterprise/2026-12-05-v4-00/ui/before/mobile.png)

Review baseline and candidate pairs at 1440 and 390. Use 320 for narrow reflow, 768 for tablet navigation and 1024 for a first desktop-sized breakpoint above tablet. Inspect heading, primary action, forms, tables and next action with real seeded data. Capture only synthetic and non-secret states. Note missing states and confirm layout through actual screenshots and browser metadata at each stage.

Edge recorded 238 HTTPS screen/viewport pairs across 320, 390, 768, 1024 and 1440 CSS px, with zero whole-viewport overflow, axe violations, incomplete results or unexpected assets or origins. The existing 50-pair companion recorded 16 passed behavioral and manual checks. A fresh local demo added a 375 px keyboard check for all five roles. The selected views and critical states are in the [screenshot atlas](screenshot-atlas.md). [HTTPS QA](../../../evidence/enterprise/2026-12-05-v4-08/verification.md) · [375 px result](../../../evidence/enterprise/2026-12-05-v4-10/drawer-375.json)
