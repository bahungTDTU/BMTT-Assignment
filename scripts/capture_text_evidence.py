"""Capture excerpts from the observed console evidence in a local browser."""
from html import escape
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent.parent / "evidence"


def evidence_document(title, output):
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><title>{escape(title)}</title>
<style>
body {{ color: #142a43; background: #f3f7fb; padding: 30px; font: 17px system-ui; }}
h1 {{ margin-bottom: .4rem; }} p {{ margin-top: .4rem; color: #485e73; }}
pre {{ padding: 25px; background: white; border: 1px solid #cdd9e4;
       font: 15px/1.5 Consolas, monospace; overflow-wrap: anywhere; white-space: pre-wrap; }}
</style>
<h1>{escape(title)}</h1>
<p>University Records System · excerpt from the captured local command output</p>
<pre>{escape(output)}</pre>
"""


def run():
    raw_hashes = (ROOT / "test-results/password-hashes-redacted.txt").read_text(encoding="utf-8-sig")
    raw_suite = (ROOT / "test-results/pytest.txt").read_text(encoding="utf-8-sig").splitlines()
    summary = "\n".join(raw_suite[:8] + ["", "… remaining cases in pytest.txt …", ""] + raw_suite[-12:])
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv("URS_BROWSER_CHANNEL"))
        page = browser.new_page(viewport={"width": 1190, "height": 775})
        for title, output, filename in [
            ("PostgreSQL password hash evidence", raw_hashes, "T05-password-hashes-redacted.png"),
            ("Security test results", summary, "test-suite-results.png"),
        ]:
            page.set_content(evidence_document(title, output))
            page.screenshot(path=ROOT / "screenshots" / filename, full_page=True)
        browser.close()


if __name__ == "__main__":
    run()
