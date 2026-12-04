"""Render the editable report and system data-flow diagram."""
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape
import re

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent.parent
WIDTH = 485
INK = "#122941"
ACCENT = "#075786"
LIGHT = "#EDF5FA"
LINE = "#ADC2D1"
SOURCE = ROOT / "docs/report.md"
DIAGRAM = ROOT / "docs/diagrams/system-flow.png"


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


def draw_diagram():
    image = PILImage.new("RGB", (1280, 655), "white")
    draw = ImageDraw.Draw(image)
    title, item, detail = image_font(24, True), image_font(23, True), image_font(19)

    for coords, label in [((10, 12, 250, 530), "Untrusted client"),
                          ((286, 12, 911, 530), "Application boundary"),
                          ((947, 12, 1270, 530), "PostgreSQL boundary")]:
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

    node((26, 160, 233, 268), "Browser", "Credentials, cookie\nand form data")
    node((314, 154, 560, 266), "Django session", "Authentication, CSRF\nand opaque sessions")
    node((639, 154, 883, 266), "Request policy", "Active role, action\nand record scope")
    node((639, 329, 883, 437), "Records service", "Scoped ORM queries\nand atomic writes")
    node((314, 329, 560, 437), "Audit service", "Actor, resource, result\nand fixed reason code")
    node((970, 90, 1246, 178), "Sessions", "Server-side state")
    node((970, 266, 1246, 367), "Academic records", "Accounts and role data")
    node((970, 417, 1246, 508), "Audit history", "Runtime append and read")
    node((26, 547, 365, 641), "Trusted setup · urs_owner", "Migrations, grants and demo seed")
    arrow([(233, 206), (314, 206)])
    arrow([(560, 205), (639, 205)])
    arrow([(438, 154), (438, 107), (969, 107)], "Session state", (665, 80))
    arrow([(760, 266), (760, 329)], "Allowed", (772, 279))
    arrow([(639, 245), (600, 245), (600, 300), (438, 300), (438, 329)],
          "Denied", (494, 274))
    arrow([(639, 373), (560, 373)])
    arrow([(883, 346), (969, 346)])
    arrow([(438, 437), (438, 478), (969, 478)], "Append event", (613, 448))
    arrow([(365, 596), (1110, 596), (1110, 530)], "Separate database connection", (607, 559))
    image.save(DIAGRAM)


def result_text():
    junit = ROOT / "evidence/test-results/junit.xml"
    cases = list(ElementTree.parse(junit).iter("testcase"))
    failed = sum(case.find("failure") is not None or case.find("error") is not None for case in cases)
    skipped = sum(case.find("skipped") is not None for case in cases)
    return f"{len(cases)} collected · {len(cases) - failed - skipped} passed · {failed} failed · {skipped} skipped"


STYLES = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=28, leading=32,
                            textColor=colors.HexColor(INK), spaceAfter=14),
    "heading": ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=15, leading=19,
                              textColor=colors.HexColor(ACCENT), spaceBefore=10, spaceAfter=7),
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
    proportions = {2: [0.29, 0.71], 3: [0.29, 0.31, 0.40], 6: [0.29, 0.12, 0.14, 0.14, 0.12, 0.19]}
    rows = [[paragraph(cell, "th") for cell in columns[0]]]
    rows.extend([paragraph(cell, "td") for cell in row] for row in columns[2:])
    table = Table(rows, colWidths=[WIDTH * scale for scale in proportions[count]], repeatRows=1,
                  hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(INK)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor(LIGHT), colors.white]),
        ("LINEBELOW", (0, 1), (-1, -1), .4, colors.HexColor(LINE)),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor(LINE))
    canvas.line(53, 53, 538, 53)
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor(ACCENT))
    canvas.drawString(53, 37, "UNIVERSITY RECORDS SYSTEM  /  INFORMATION SECURITY")
    canvas.drawRightString(538, 37, str(doc.page))
    canvas.restoreState()


def build():
    draw_diagram()
    story, buffered_table = [], []
    for line in SOURCE.read_text(encoding="utf-8").splitlines() + [""]:
        if line.startswith("|"):
            buffered_table.append(line)
            continue
        if buffered_table:
            story.extend([report_table(buffered_table), Spacer(1, 9)])
            buffered_table.clear()
        if line == "---":
            story.append(PageBreak())
        elif line == "[[dfd]]":
            story.extend([Image(str(DIAGRAM), width=WIDTH, height=WIDTH * 655 / 1280,
                                hAlign="LEFT"), Spacer(1, 13)])
        elif line == "[[results]]":
            story.append(paragraph(result_text(), "heading"))
        elif line.startswith("## "):
            story.append(paragraph(line[3:], "heading"))
        elif line.startswith("# "):
            story.append(paragraph(line[2:], "title"))
        elif line.startswith("- "):
            story.append(paragraph("• " + line[2:], "list"))
        elif line:
            story.append(paragraph(line, "body"))
    document = SimpleDocTemplate(str(ROOT / "report.pdf"), pagesize=A4, title="University Records System",
                                 subject="Design, Implement, and Audit Secure Access Control",
                                 leftMargin=53, rightMargin=53, topMargin=53, bottomMargin=65)
    document.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    build()
