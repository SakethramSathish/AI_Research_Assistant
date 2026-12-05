"""PDF research report generator using ReportLab with XML-safe escaping."""

import io
from typing import Dict, List
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer


def _safe_text(value: object) -> str:
    """Escape text for ReportLab Paragraph XML markup."""
    if value is None:
        return ""
    return escape(str(value))


def generate_pdf_bytes(
    title: str,
    query: str,
    per_source: List[Dict],
    consolidated: str,
    bullets: List[str],
    references: List[Dict],
) -> bytes:
    """Generate a formatted PDF report and return raw PDF bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=42,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    heading_style = ParagraphStyle(
        "NBHeading2",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#111111"),
        spaceBefore=10,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "NBBody",
        parent=styles["Normal"],
        leading=15,
        textColor=colors.HexColor("#1E1E22"),
    )

    story = [
        Paragraph(_safe_text(title), styles["Title"]),
        Spacer(1, 0.08 * inch),
        Paragraph(f"<b>Query:</b> {_safe_text(query)}", body_style),
        Spacer(1, 0.12 * inch),
        HRFlowable(width="100%", thickness=2, color=colors.HexColor("#111111")),
        Spacer(1, 0.2 * inch),
        Paragraph("<b>Research Summary</b>", heading_style),
        Paragraph(_safe_text(consolidated or "No summary available."), body_style),
        Spacer(1, 0.18 * inch),
        Paragraph("<b>Key Points</b>", heading_style),
    ]

    if bullets:
        for bullet in bullets:
            story.append(Paragraph(f"• {_safe_text(bullet)}", body_style))
            story.append(Spacer(1, 0.04 * inch))
    else:
        story.append(Paragraph("No key points available.", body_style))

    story.append(Spacer(1, 0.18 * inch))
    story.append(Paragraph("<b>Per-Source Summaries</b>", heading_style))

    if per_source:
        for source in per_source:
            label = source.get("title") or source.get("url") or "Untitled Source"
            story.append(Paragraph(f"<b>{_safe_text(label)}</b>", styles["Heading3"]))
            story.append(Paragraph(_safe_text(source.get("summary") or "No summary."), body_style))
            if source.get("url"):
                href = quoteattr(str(source.get("url")))
                story.append(
                    Paragraph(
                        f"<font size='9' color='#2563EB'><a href={href}>{_safe_text(source.get('url'))}</a></font>",
                        body_style,
                    )
                )
            story.append(Spacer(1, 0.1 * inch))
    else:
        story.append(Paragraph("No per-source summaries available.", body_style))

    story.append(Spacer(1, 0.18 * inch))
    story.append(Paragraph("<b>References</b>", heading_style))

    if references:
        for idx, ref in enumerate(references, 1):
            url = ref.get("url") or ""
            label = ref.get("title") or url or f"Reference {idx}"
            if url:
                href = quoteattr(str(url))
                story.append(
                    Paragraph(
                        f"[{idx}] <a href={href} color='#2563EB'>{_safe_text(label)}</a>",
                        body_style,
                    )
                )
            else:
                story.append(Paragraph(f"[{idx}] {_safe_text(label)}", body_style))
            story.append(Spacer(1, 0.04 * inch))
    else:
        story.append(Paragraph("No references available.", body_style))

    doc.build(story)
    buf.seek(0)
    return buf.read()
