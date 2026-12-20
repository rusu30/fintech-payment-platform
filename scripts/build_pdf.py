#!/usr/bin/env python3
"""Regenerate docs/Fintech-Payment-Platform-Guide.pdf from docs/guide.md.

Free tooling only:  pip install reportlab
Usage:              python3 scripts/build_pdf.py
"""
import pathlib
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (HRFlowable, ListFlowable, ListItem, PageBreak,
                                Paragraph, Preformatted, SimpleDocTemplate,
                                Spacer)

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "guide.md"
OUT = ROOT / "docs" / "Fintech-Payment-Platform-Guide.pdf"

NAVY = colors.HexColor("#0f2a43")
ACCENT = colors.HexColor("#c0392b")
GREY = colors.HexColor("#444444")

styles = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=28,
                            leading=34, textColor=NAVY, alignment=TA_CENTER),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=14,
                               leading=19, textColor=GREY, alignment=TA_CENTER),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=15,
                         leading=19, textColor=NAVY, spaceBefore=14, spaceAfter=6),
    "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=12,
                         leading=16, textColor=ACCENT, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5,
                           leading=15.5, alignment=TA_JUSTIFY, spaceAfter=6),
    "quote": ParagraphStyle("quote", fontName="Helvetica-Oblique", fontSize=10,
                            leading=14.5, textColor=GREY, leftIndent=12,
                            borderPadding=(6, 6, 6), spaceAfter=8),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=8.5, leading=11.5,
                           backColor=colors.HexColor("#f2f4f7"),
                           borderPadding=(8, 8, 8), spaceAfter=8),
}


def inline(text):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r'<font face="Courier" size="9">\1</font>', text)
    return text


def build():
    lines = SRC.read_text().splitlines()
    story, para, code, bullets = [], [], [], []
    first_heading = True

    def flush_para():
        if para:
            story.append(Paragraph(inline(" ".join(para)), styles["body"]))
            para.clear()

    def flush_bullets():
        if bullets:
            story.append(ListFlowable(
                [ListItem(Paragraph(inline(b), styles["body"])) for b in bullets],
                bulletType="bullet", leftIndent=14))
            bullets.clear()

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("```"):
            flush_para(); flush_bullets(); code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            story.append(Preformatted("\n".join(code), styles["code"]))
        elif line.startswith("# "):
            flush_para(); flush_bullets()
            style = "title" if first_heading else "h2"
            story.append(Spacer(1, 22 * mm if first_heading else 4 * mm))
            story.append(Paragraph(inline(line[2:]), styles[style]))
            first_heading = False
        elif line.startswith("## "):
            flush_para(); flush_bullets()
            text = line[3:]
            # Cover-page subtitle lines stay centred until section 1.
            if text[0].isdigit():
                story.append(Paragraph(inline(text), styles["h2"]))
            else:
                story.append(Paragraph(inline(text), styles["subtitle"]))
        elif line.startswith("### "):
            flush_para(); flush_bullets()
            story.append(Paragraph(inline(line[4:]), styles["h3"]))
        elif line.strip() == "---":
            flush_para(); flush_bullets()
            story.append(HRFlowable(width="100%", color=ACCENT, thickness=1.2,
                                    spaceBefore=6, spaceAfter=6))
        elif line.startswith("> "):
            flush_para(); flush_bullets()
            quote = [line[2:]]
            while i + 1 < len(lines) and lines[i + 1].startswith("> "):
                i += 1; quote.append(lines[i][2:])
            story.append(Paragraph(inline(" ".join(quote)), styles["quote"]))
        elif line.startswith("- "):
            flush_para(); bullets.append(line[2:])
        elif re.match(r"^\d+\. ", line):
            flush_para(); flush_bullets()
            story.append(Paragraph(inline(line), styles["body"]))
        elif line.strip() == "":
            flush_para(); flush_bullets()
        else:
            para.append(line.strip())
        i += 1
    flush_para(); flush_bullets()

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GREY)
        canvas.drawString(15 * mm, 12 * mm,
                          "Fintech Payment Platform - Sumedh Lokhande - sumedhlokhande.in/work")
        canvas.drawRightString(A4[0] - 15 * mm, 12 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(str(OUT), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Fintech Payment Platform - Project Guide",
                            author="Sumedh Lokhande")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
