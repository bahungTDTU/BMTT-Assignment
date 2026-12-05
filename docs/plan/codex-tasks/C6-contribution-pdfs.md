# Task C6: Contribution statement tooling (no content authoring)

Read `AGENTS.md` first. **You must not write any member's statement.** You build the tooling only.

## Work

1. Create `contribution/member-a.md`, `member-b.md` and `member-c.md` from `contribution/statement-template.md`, with every field left as `Pending actual details.` and the slot letter and primary responsibility filled in from the assignment table. If any of these files already exists, leave it unchanged.
2. Create `scripts/build_contributions.py`, which:
   - converts each `contribution/member-{a,b,c}.md` to `contribution/member-{a,b,c}.pdf` with ReportLab, in the same visual style as `scripts/build_report.py` (headings, paragraphs, simple tables);
   - appends an "Appendix: repository commits" table generated from `git log --format='%h|%an|%ad|%s' --date=short`, filtered by the git author names or emails listed for that member in `submission/team.json`. Add an optional `"git_authors": []` array per member to `team.example.json`. If the list is empty, the appendix says "No author mapping configured";
   - refuses (non-zero exit with a clear message) when a statement still contains `Pending`, unless `--draft` is passed, which watermarks every page with "DRAFT";
   - never invents hours, tasks or commits.
3. Document the workflow in `contribution/README.md`: each member edits their own `.md`, commits it under their own account, then someone runs the script.

## Acceptance criteria

- `python scripts/build_contributions.py` exits non-zero now because the statements are Pending.
- `python scripts/build_contributions.py --draft` produces three DRAFT PDFs, which you then delete so no drafts are left in the repository.
- No statement content has been fabricated.
