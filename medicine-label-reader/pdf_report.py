"""Create the PDF report: component name, ideal dose and overdose effect."""
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from PIL import ImageOps
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

TITLE = "Medicine Component Report"
SUBTITLE = "Intelligent Medicine Label Recognition and Drug Information Retrieval System"
DISCLAIMER = ("This report is generated automatically for educational and awareness purposes only. "
              "It is not medical advice. Always follow the prescription or the product label, and "
              "consult a doctor or pharmacist before taking any medicine. In an emergency, contact "
              "your local emergency number.")

INK = colors.HexColor("#1F2933")
MUTED = colors.HexColor("#616E7C")
ACCENT = colors.HexColor("#0B6E4F")
LINE = colors.HexColor("#D9E2EC")
HEADER_BG = colors.HexColor("#E8F3EE")


def _styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Title"], fontName="Helvetica-Bold",
                                fontSize=20, leading=24, textColor=INK, alignment=0, spaceAfter=2),
        "subtitle": ParagraphStyle("subtitle", parent=base["Normal"], fontSize=9.5,
                                   leading=12, textColor=MUTED),
        "meta": ParagraphStyle("meta", parent=base["Normal"], fontSize=9, leading=12, textColor=INK),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold",
                             fontSize=12, leading=15, textColor=ACCENT, spaceBefore=10, spaceAfter=6),
        "cell": ParagraphStyle("cell", parent=base["Normal"], fontSize=9, leading=12, textColor=INK),
        "cell_bold": ParagraphStyle("cell_bold", parent=base["Normal"], fontName="Helvetica-Bold",
                                    fontSize=10, leading=13, textColor=INK),
        "cell_small": ParagraphStyle("cell_small", parent=base["Normal"], fontSize=8, leading=10,
                                     textColor=MUTED),
        "head": ParagraphStyle("head", parent=base["Normal"], fontName="Helvetica-Bold",
                               fontSize=9, leading=11, textColor=INK),
        "num": ParagraphStyle("num", parent=base["Normal"], fontSize=9, leading=12,
                              textColor=MUTED, alignment=TA_CENTER),
        "ocr": ParagraphStyle("ocr", parent=base["Code"], fontName="Courier", fontSize=8,
                              leading=10, textColor=INK),
        "note": ParagraphStyle("note", parent=base["Normal"], fontSize=8, leading=10.5,
                               textColor=MUTED),
    }


def _p(text, style):
    return Paragraph(escape(text or "").replace("\n", "<br/>"), style)


def _thumbnail(image_path, max_w=45 * mm, max_h=45 * mm):
    """Small JPEG copy of the uploaded photo, so the PDF stays light."""
    with PILImage.open(image_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((600, 600))
        buffer = BytesIO()
        im.save(buffer, format="JPEG", quality=85)
        w, h = im.size
    buffer.seek(0)
    scale = min(max_w / w, max_h / h)
    return Image(buffer, width=w * scale, height=h * scale)


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, SUBTITLE)
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_report(pdf_path, image_path, original_filename, components, ocr_text):
    """Write the PDF report to pdf_path."""
    s = _styles()
    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=18 * mm, title=TITLE,
                            author="Medicine Label Reader")
    story = []

    # Header: title + details on the left, label photo on the right
    generated = datetime.now().strftime("%d %b %Y, %I:%M %p")
    left = [
        _p(TITLE, s["title"]),
        _p(SUBTITLE, s["subtitle"]),
        Spacer(1, 6),
        Paragraph(f"<b>Uploaded image:</b> {escape(original_filename)}", s["meta"]),
        Paragraph(f"<b>Generated on:</b> {generated}", s["meta"]),
        Paragraph(f"<b>Components identified:</b> {len(components)}", s["meta"]),
    ]
    header = Table([[left, _thumbnail(image_path)]], colWidths=[None, 50 * mm])
    header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    story += [header, Spacer(1, 8)]

    story.append(_p("Drug component information", s["h2"]))
    if components:
        rows = [[_p("#", s["head"]), _p("Name of component", s["head"]),
                 _p("Ideal dose", s["head"]), _p("Overdose effect", s["head"])]]
        for i, c in enumerate(components, start=1):
            name_cell = [_p(c["name"], s["cell_bold"])]
            if c.get("strength"):
                name_cell.append(_p(f"On label: {c['strength']}", s["cell_small"]))
            rows.append([_p(str(i), s["num"]), name_cell,
                         _p(c["ideal_dose"], s["cell"]), _p(c["overdose_effect"], s["cell"])])
        table = Table(rows, colWidths=[9 * mm, 38 * mm, 61 * mm, 66 * mm], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT),
            ("LINEBELOW", (0, 1), (-1, -1), 0.4, LINE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(table)
    else:
        story.append(_p("No known medicine components were found in this image. Try a clearer, "
                        "well-lit photo of the composition section of the label, or add the "
                        "component to the medicine database.", s["cell"]))

    # Text read by OCR (for checking), kept short
    text = (ocr_text or "").strip()
    if text:
        lines = text.splitlines()
        if len(lines) > 25:
            lines = lines[:25] + ["..."]
        story.append(KeepTogether([_p("Text extracted by OCR", s["h2"]),
                                   _p("\n".join(lines), s["ocr"])]))

    story += [Spacer(1, 12), _p(DISCLAIMER, s["note"])]
    sources = sorted({c["source"] for c in components if c.get("source")})
    if sources:
        story.append(Spacer(1, 4))
        story.append(_p("Sources: " + "  |  ".join(sources), s["note"]))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return pdf_path
