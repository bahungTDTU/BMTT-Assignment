# Task C4: Make the documentation consistent with literal T18/T19 coverage

Read `AGENTS.md` first. This task depends on C3, which recorded real results under `evidence/final/`.

## Work

1. Find every statement that T18 or T19 is partial, unverified, unexecuted or "defensive only":

   ```sh
   grep -rniE "partial|literal|T18|T19|unexecuted|unverified" docs README.md evidence/evidence-index.md
   ```

   Historical evidence files under `evidence/enterprise/**` are dated records. **Do not edit them.**
2. Update these files to state the truth now. T18 is covered by T54/T55 and T19 by T56/T57, both executed and passed, and they link to `evidence/final/<date>/`:
   - `docs/traceability.md`: set T18 and T19 to Verified, update REQ-04 and REQ-09, and add T54–T57 to the category table (injection/input validation).
   - `docs/test-plan.md`: add T54–T57 rows (ID, preconditions, actor, action, expected).
   - `docs/test-results.md`: regenerate with `python scripts/summarize_tests.py` if possible, otherwise edit by hand. It must show the real totals and include an Evidence column.
   - `docs/report.md`: Evidence status, Test plan and results, Scope of mandatory scenarios, Conclusion, and every test count (150 becomes the new real total).
   - `docs/threat-model.md`: point the SQLi and XSS rows at T54–T57.
   - `docs/demo-script.md`: change only the T18/T19 sentence. C8 does the rest.
   - `docs/upgrade/v4/release-notes.md`, `docs/upgrade/v4/release-gates.md`, `docs/upgrade/release-checklist.md`, `docs/upgrade/progress.md`: append a dated "Final assignment closure" entry instead of rewriting history.
   - `evidence/evidence-index.md` and `README.md`: add the final evidence rows and test counts.
3. Keep the wording concise and factual. Do not claim anything the evidence does not show.

## Acceptance criteria

- The grep above finds no current-status claim that T18/T19 are partial. Matches in dated historical sections are acceptable only if a later entry clearly supersedes them.
- Every test count in `README.md`, `docs/report.md` and `docs/traceability.md` equals the real count in `evidence/final/<date>/verification.md`.
- No broken relative links: write a small link check, or use `grep -o "\](\.\.\?/[^)]*)"` and test each path.
