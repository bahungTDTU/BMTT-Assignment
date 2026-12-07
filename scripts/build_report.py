"""Render the editable report and system data-flow diagram.

Report build dependencies: ReportLab and Pillow. Use --check to verify
the rendered body length, required headings, and submission placeholders.
"""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
import sys
from xml.etree import ElementTree
from xml.sax.saxutils import escape
import re

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent.parent
WIDTH = 485
INK = "#122941"
ACCENT = "#075786"
LIGHT = "#EDF5FA"
LINE = "#ADC2D1"
SOURCE = ROOT / "docs/report.md"
DIAGRAM = ROOT / "docs/diagrams/system-flow.png"
TEAM = ROOT / "submission/team.json"
GROUP_FIELDS = {"class_id": "Class ID", "group_id": "Group ID", "submitter_student_id": "Submitter student ID"}
MEMBER_COLUMNS = {"slot": "Slot", "name": "Name", "student_id": "Student ID", "responsibility": "Responsibility"}
REQUIRED_HEADINGS = (
    "Title/group information", "System overview", "Threat model", "Access-control matrix",
    "Security architecture", "Implementation", "Database security", "Test plan and results",
    "Remaining risks", "Conclusion", "References", "Individual contribution summary",
)
PENDING = re.compile(r"\bPENDING\b")
APPENDIX = re.compile(r"^(?:Appendix|Appendices)\b", re.IGNORECASE)
TEAM_PENDING_EXIT = 3


def load_team():
    source = TEAM if TEAM.exists() else TEAM.with_name("team.example.json")
    team = json.loads(source.read_text(encoding="utf-8-sig"))
    members = team["members"]
    if not isinstance(members, list) or not members:
        raise ValueError("members must be a non-empty list")

    def fields(record, keys):
        values = {}
        for key in keys:
            value = record.get(key, "")
            if not isinstance(value, str):
                raise ValueError(f"{key} must be a string")
            values[key] = value.strip() or "PENDING"
        return values

    return (source, fields(team, GROUP_FIELDS),
            [fields(member, (*MEMBER_COLUMNS, "summary")) for member in members])


def team_font():
    for path in (
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ):
        if path.is_file():
            pdfmetrics.registerFont(TTFont("TeamText", str(path)))
            return "TeamText"
    return "Helvetica"


def image_font(size, bold=False):
    names = (
        f"C:/Windows/Fonts/segoe{'uib' if bold else 'ui'}.ttf",
        f"DejaVuSans{'-Bold' if bold else ''}.ttf",
    )
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def draw_diagram(destination):
    image = PILImage.new("RGB", (1280, 655), "white")
    draw = ImageDraw.Draw(image)
    title, item, detail = image_font(24, True), image_font(23, True), image_font(19)

    for coords, label in [((10, 12, 222, 530), "Untrusted client"),
                          ((249, 12, 894, 530), "Local staging application"),
                          ((921, 12, 1270, 530), "Private PostgreSQL network")]:
        draw.rounded_rectangle(coords, radius=15, fill=LIGHT, outline=LINE, width=2)
        draw.text((coords[0] + 18, 26), label, font=title, fill=ACCENT)

    def node(coords, name, description):
        draw.rounded_rectangle(coords, radius=10, fill="white", outline=LINE, width=2)
        x, y = coords[:2]
        draw.text((x + 12, y + 12), name, font=item, fill=INK)
        draw.multiline_text((x + 12, y + 41), description, font=detail, fill=INK, spacing=3)

    def arrow(points, label="", label_at=None):
        draw.line(points, fill=ACCENT, width=3)
        x, y = points[-1]
        previous_x, previous_y = points[-2]
        if x == previous_x:
            sign = 1 if y > previous_y else -1
            tip = [(x, y), (x - 7, y - 12 * sign), (x + 7, y - 12 * sign)]
        else:
            sign = 1 if x > previous_x else -1
            tip = [(x, y), (x - 12 * sign, y - 7), (x - 12 * sign, y + 7)]
        draw.polygon(tip, fill=ACCENT)
        if label:
            draw.text(label_at, label, font=detail, fill=ACCENT)

    node((27, 147, 204, 260), "Browser", "Forms and\nopaque cookie")
    node((269, 147, 461, 260), "Nginx", "Loopback HTTPS\nand proxy limits")
    node((536, 147, 868, 260), "Gunicorn / Django", "Authentication, MFA,\nCSRF and sessions")
    node((536, 325, 868, 433), "Role and record policy", "Scoped ORM queries\nand atomic writes")
    node((269, 325, 461, 433), "Audit service", "Typed events and\nrequest correlation")
    node((940, 76, 1250, 175), "Session and identity", "Server sessions, factors\nand recovery verifiers")
    node((940, 237, 1250, 345), "Academic records", "Accounts, records, grades,\nrevisions and previews")
    node((940, 407, 1250, 504), "Security audit", "Runtime append and read")
    node((27, 550, 416, 638), "Trusted setup / urs_owner", "Migrations, grants, catalog and recovery")
    arrow([(204, 202), (269, 202)], "TLS", (217, 174))
    arrow([(461, 202), (536, 202)], "Socket", (468, 174))
    arrow([(697, 147), (697, 108), (940, 108)], "Session state", (733, 78))
    arrow([(699, 260), (699, 325)], "Active role", (709, 276))
    arrow([(536, 376), (461, 376)])
    arrow([(868, 363), (905, 363), (905, 294), (940, 294)])
    arrow([(361, 433), (361, 470), (940, 470)], "Events via urs_app", (575, 444))
    arrow([(416, 598), (1090, 598), (1090, 530)], "Separate trusted connection", (655, 566))
    image.save(destination, format=None if isinstance(destination, Path) else "PNG")


def result_text():
    junit = ROOT / "evidence/enterprise/2026-12-05-v4-09/native-junit.xml"
    cases = list(ElementTree.parse(junit).iter("testcase"))
    failed = sum(case.find("failure") is not None or case.find("error") is not None for case in cases)
    skipped = sum(case.find("skipped") is not None for case in cases)
    return f"Windows with Edge passed {len(cases) - failed - skipped}/{len(cases)}, with {failed} failed and {skipped} skipped"


STYLES = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=28, leading=32,
                            textColor=colors.HexColor(INK), spaceAfter=14, keepWithNext=True),
    "heading": ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=15, leading=19,
                              textColor=colors.HexColor(ACCENT), spaceBefore=10, spaceAfter=7,
                              keepWithNext=True),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15.7,
                           textColor=colors.HexColor(INK), spaceAfter=10, alignment=TA_LEFT),
    "list": ParagraphStyle("list", fontName="Helvetica", fontSize=10.5, leading=14.2,
                           textColor=colors.HexColor(INK), leftIndent=12, spaceAfter=6),
    "th": ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8.7, leading=11.5,
                         textColor=colors.white),
    "td": ParagraphStyle("td", fontName="Helvetica", fontSize=9, leading=12.1,
                         textColor=colors.HexColor(INK)),
}


def paragraph(value, style):
    raw = escape(value)
    raw = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", raw)
    raw = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", raw)
    raw = re.sub(r"(https://[^\s]+)", r'<a href="\1" color="#075786">\1</a>', raw)
    return Paragraph(raw, STYLES[style])


def report_table(blocks):
    columns = [[item.strip() for item in row.strip("|").split("|")] for row in blocks]
    count = len(columns[0])
    proportions = {2: [0.29, 0.71], 3: [0.27, 0.31, 0.42], 4: [0.22, 0.27, 0.29, 0.22],
                   6: [0.30, 0.13, 0.135, 0.135, 0.135, 0.165]}
    rows = [[paragraph(cell, "th") for cell in columns[0]]]
    rows.extend([paragraph(cell, "td") for cell in row] for row in columns[2:])
    return styled_table(rows, proportions[count])


def styled_table(rows, proportions):
    table = Table(rows, colWidths=[WIDTH * scale for scale in proportions], repeatRows=1,
                  hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(INK)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor(LIGHT), colors.white]),
        ("LINEBELOW", (0, 1), (-1, -1), .4, colors.HexColor(LINE)),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return table


def team_paragraph(value, style, font, label=""):
    content = escape(value).replace("\n", "<br/>")
    return Paragraph(f'{label}<font name="{font}">{content}</font>', STYLES[style])


def group_block(group, members, font):
    rows = [[paragraph(label, "th") for label in MEMBER_COLUMNS.values()]]
    rows.extend([team_paragraph(member[key], "td", font) for key in MEMBER_COLUMNS] for member in members)
    return [
        *(team_paragraph(group[key], "body", font, f"<b>{label}</b> ") for key, label in GROUP_FIELDS.items()),
        styled_table(rows, [0.10, 0.29, 0.20, 0.41]),
        Spacer(1, 9),
    ]


class ReportDocument(SimpleDocTemplate):
    def beforeDocument(self):
        self.heading_pages = {}
        self.appendix_page = None

    def afterFlowable(self, flowable):
        heading = getattr(flowable, "report_heading", None)
        if heading is None:
            return
        if getattr(flowable, "starts_appendix", False) and self.appendix_page is None:
            self.appendix_page = self.page
        self.heading_pages.setdefault(heading, self.page)

    @property
    def body_pages(self):
        return self.appendix_page - 1 if self.appendix_page is not None else self.page


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor(LINE))
    canvas.line(53, 53, 538, 53)
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor(ACCENT))
    canvas.drawString(53, 37, "UNIVERSITY RECORDS SYSTEM  /  INFORMATION SECURITY")
    canvas.drawRightString(538, 37, str(doc.page))
    canvas.restoreState()


def build(output, diagram):
    team_source, group, members = load_team()
    source_text = SOURCE.read_text(encoding="utf-8")
    pending_team = any(PENDING.search(value) for record in [group, *members] for value in record.values())
    pending_report = PENDING.search(source_text) is not None
    if pending_team:
        print(f"Warning: PENDING team values remain in {team_source.relative_to(ROOT)}. "
              "Complete submission/team.json before submission.", file=sys.stderr)
    if pending_report:
        print("Warning: PENDING remains in docs/report.md.", file=sys.stderr)

    for destination in (output, diagram):
        if isinstance(destination, Path):
            destination.parent.mkdir(parents=True, exist_ok=True)
    draw_diagram(diagram)
    diagram_input = str(diagram) if isinstance(diagram, Path) else diagram
    font = team_font()
    story, buffered_table = [], []
    in_appendix = False
    for line in source_text.splitlines() + [""]:
        if line.startswith("|"):
            buffered_table.append(line)
            continue
        if buffered_table:
            story.extend([report_table(buffered_table), Spacer(1, 9)])
            buffered_table.clear()
        if line == "---":
            story.append(PageBreak())
        elif line == "[[group-info]]":
            story.append(KeepTogether(group_block(group, members, font)))
        elif line == "[[contribution-summary]]":
            for member in members:
                label = escape(f'{member["slot"]} · {member["name"]}')
                story.append(team_paragraph(member["summary"], "body", font,
                                            f'<font name="{font}">{label}</font><br/>'))
        elif line == "[[dfd]]":
            story.extend([Image(diagram_input, width=WIDTH, height=WIDTH * 655 / 1280,
                                hAlign="LEFT"), Spacer(1, 13)])
        elif line == "[[results]]":
            story.append(paragraph(result_text(), "heading"))
        elif line.startswith(("# ", "## ")):
            level, heading = line.split(" ", 1)
            flowable = paragraph(heading, "title" if level == "#" else "heading")
            flowable.report_heading = heading
            if level == "#" and APPENDIX.match(heading) and not in_appendix:
                if story and not isinstance(story[-1], PageBreak):
                    story.append(PageBreak())
                flowable.starts_appendix = True
                in_appendix = True
            story.append(flowable)
        elif line.startswith("- "):
            story.append(paragraph("- " + line[2:], "list"))
        elif line:
            story.append(paragraph(line, "body"))
    pdf_output = str(output) if isinstance(output, Path) else output
    document = ReportDocument(pdf_output, pagesize=A4, title="University Records System",
                              subject="Design, Implement, and Audit Secure Access Control",
                              leftMargin=53, rightMargin=53, topMargin=53, bottomMargin=65)
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    return document, pending_team, pending_report


def compliance_errors(document, pending):
    errors = []
    if not 5 <= document.body_pages <= 10:
        errors.append(f"Expected 5–10 body pages, found {document.body_pages}.")
    missing = [heading for heading in REQUIRED_HEADINGS
               if document.heading_pages.get(heading, document.body_pages + 1) > document.body_pages]
    if missing:
        errors.append(f"Missing required body headings: {', '.join(missing)}.")
    if pending:
        errors.append("PENDING values remain.")
    return errors


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "report.pdf")
    parser.add_argument("--diagram", type=Path, default=DIAGRAM)
    parser.add_argument("--check", action="store_true", help="Fail if the report is not ready for submission.")
    parser.add_argument("--no-write", action="store_true", help="Render in memory without updating the PDF or diagram.")
    options = parser.parse_args()
    output, diagram = (BytesIO(), BytesIO()) if options.no_write else (options.output, options.diagram)
    document, pending_team, pending_report = build(output, diagram)
    if options.check:
        errors = compliance_errors(document, pending_report)
        if errors:
            parser.exit(1, "Report check failed:\n" + "\n".join(f"- {error}" for error in errors) + "\n")
        if pending_team:
            parser.exit(TEAM_PENDING_EXIT if options.no_write else 1,
                        "Report check failed: PENDING team values remain.\n")
        print(f"Report check passed ({document.body_pages} body pages).")
