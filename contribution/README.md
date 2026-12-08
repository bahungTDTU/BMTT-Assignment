# Individual contribution statements

1. Each member edits their own `member-a.md` or `member-b.md` and replaces every `Pending actual details.` entry with their actual information. Use headings, paragraphs, bullets and simple pipe tables. Use full URLs for commit or review links.
2. Each member commits their statement using their own Git account and author identity. The group has two members. Each member peer-reviews the other's statement before building the submission PDFs.
3. In `submission/team.json`, optionally set each member's `git_authors` array to the exact author names or emails they use in Git. The appendix includes matching commits from the current Git history. A missing or empty mapping displays “No author mapping configured”.
4. One member runs the following command from the repository root to write both PDFs to `contribution/`.

   ```powershell
   .\.venv\Scripts\python.exe scripts/build_contributions.py
   ```

The build exits with an error while any statement contains a `Pending` marker. Add `--draft` to preview incomplete statements. Drafts use the same output filenames and carry a DRAFT watermark on every page. Delete preview PDFs after review.
