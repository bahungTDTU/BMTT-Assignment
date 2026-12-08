"""Render the two individual contribution statements and their commit appendices."""

from argparse import ArgumentParser
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Spacer
from reportlab.platypus.doctemplate import LayoutError

from build_report import ROOT, TEAM, footer, paragraph, styled_table, team_font, team_paragraph


CONTRIBUTION = ROOT / "contribution"
# The group has two members.
SLOTS = ("A", "B")
PENDING = re.compile(r"\bpending\b", re.IGNORECASE)
HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
TABLE_RULE = re.compile(r":?-{3,}:?")


def author_mappings():
    if not TEAM.exists():
        return {}

    team = json.loads(TEAM.read_text(encoding="utf-8-sig"))
    if not isinstance(team, dict) or not isinstance(team.get("members"), list):
        raise ValueError("submission/team.json must contain a members array.")
    mappings = {}
    for member in team["members"]:
        if not isinstance(member, dict) or member.get("slot") not in SLOTS:
            raise ValueError("Each member in submission/team.json must have a slot of A or B.")
        slot = member["slot"]
        if slot in mappings:
            raise ValueError(f"Duplicate slot {slot} in submission/team.json.")
        authors = member.get("git_authors", [])
        if not isinstance(authors, list) or any(
            not isinstance(author, str) or not author.strip() for author in authors
        ):
            raise ValueError(f"Slot {slot} git_authors must be an array of non-empty strings.")
        mappings[slot] = {author.strip() for author in authors}
    return mappings


def repository_commits(mappings):
    commits = {slot: [] for slot in SLOTS}
    if not any(mappings.values()):
        return commits

    # Include the email for matching only. NUL delimiters preserve pipes in Git fields.
    result = subprocess.run(
        ["git", "log", "-z", "--no-show-signature", "--date=short",
         "--encoding=UTF-8", "--format=%h%x00%an%x00%ad%x00%s%x00%ae"],
        cwd=ROOT, capture_output=True, check=True, encoding="utf-8",
    )
    fields = result.stdout.split("\0")[:-1]
    for start in range(0, len(fields), 5):
        commit, name, date, subject, email = fields[start:start + 5]
        for slot, authors in mappings.items():
            if name in authors or email in authors:
                commits[slot].append((commit, name, date, subject))
    return commits


def statement_table(lines, font):
    columns = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    count = len(columns[0])
    if len(columns) < 2 or any(len(row) != count for row in columns) or not all(
        TABLE_RULE.fullmatch(cell) for cell in columns[1]
    ):
        raise ValueError("Use a separator row and the same number of cells in each Markdown table row.")

    rows = [[paragraph(cell, "th") for cell in columns[0]]]
    rows.extend([team_paragraph(cell, "td", font) for cell in row] for row in columns[2:])
    return styled_table(rows, [1 / count] * count)


def statement_flowables(source, font):
    body, table = [], []
    for line in [*source.splitlines(), ""]:
        line = line.strip()
        if line.startswith("|"):
            if body:
                yield team_paragraph(" ".join(body), "body", font)
                body.clear()
            table.append(line)
            continue
        if table:
            yield statement_table(table, font)
            yield Spacer(1, 9)
            table.clear()

        heading = HEADING.fullmatch(line)
        if body and (not line or heading or line.startswith(("- ", "* "))):
            yield team_paragraph(" ".join(body), "body", font)
            body.clear()
        if heading:
            level, label = heading.groups()
            yield paragraph(label, "title" if level == "#" else "heading")
        elif line.startswith(("- ", "* ")):
            yield team_paragraph("- " + line[2:], "list", font)
        elif line:
            body.append(line)


def commit_appendix(authors, commits, font):
    yield paragraph("Appendix: repository commits", "heading")
    if not authors:
        yield paragraph("No author mapping configured", "body")
    elif not commits:
        yield paragraph("No repository commits match the configured authors.", "body")
    else:
        rows = [[paragraph(label, "th") for label in ("Commit", "Author", "Date", "Subject")]]
        rows.extend([team_paragraph(cell, "td", font) for cell in commit] for commit in commits)
        yield styled_table(rows, [0.15, 0.22, 0.14, 0.49])


def build_pdf(destination, source, authors, commits, font, draft):
    def page_decoration(canvas, doc):
        if draft:
            width, height = doc.pagesize
            canvas.saveState()
            canvas.translate(width / 2, height / 2)
            canvas.rotate(42)
            canvas.setFillColor(colors.HexColor("#E1E9EF"))
            canvas.setFont("Helvetica-Bold", 92)
            canvas.drawCentredString(0, 0, "DRAFT")
            canvas.restoreState()
        footer(canvas, doc)

    story = [*statement_flowables(source, font), *commit_appendix(authors, commits, font)]
    document = SimpleDocTemplate(
        str(destination), pagesize=A4, title="Individual contribution statement",
        leftMargin=53, rightMargin=53, topMargin=53, bottomMargin=65,
    )
    document.build(story, onFirstPage=page_decoration, onLaterPages=page_decoration)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--draft", action="store_true",
                        help="Allow Pending placeholders and watermark every page DRAFT.")
    options = parser.parse_args()

    try:
        sources = {slot: CONTRIBUTION / f"member-{slot.lower()}.md" for slot in SLOTS}
        statements = {slot: source.read_text(encoding="utf-8-sig") for slot, source in sources.items()}
        pending = [sources[slot].name for slot, source in statements.items() if PENDING.search(source)]
        if pending and not options.draft:
            parser.exit(1, f"Pending placeholders remain in {', '.join(pending)}. "
                           "Complete the statements or use --draft.\n")

        mappings = author_mappings()
        commits = repository_commits(mappings)
        font = team_font()
        with TemporaryDirectory(dir=CONTRIBUTION) as temporary:
            destinations = {slot: source.with_suffix(".pdf") for slot, source in sources.items()}
            staging = Path(temporary)
            for slot, destination in destinations.items():
                build_pdf(staging / destination.name, statements[slot], mappings.get(slot, set()),
                          commits[slot], font, options.draft)
            for destination in destinations.values():
                (staging / destination.name).replace(destination)
                print(f"Wrote {destination.relative_to(ROOT)}")
    except (OSError, ValueError, subprocess.CalledProcessError, LayoutError) as error:
        parser.exit(1, f"Contribution build failed: {error}\n")


if __name__ == "__main__":
    main()
