from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
import io
from typing import List, Dict

def generate_pdf_bytes(title: str, query: str, per_source: List[Dict], consolidated: str, bullets: List[str], references: List[Dict]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    story = []
    
    story.append(Paragraph(title, styles['Title']))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph(f"<b>Query:</b> {query}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Add consolidated summary
    story.append(Paragraph("<b>Research Summary</b>", styles['Heading2']))
    story.append(Paragraph(consolidated or "No summary available.", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Add key points
    story.append(Paragraph("<b>Key Points</b>", styles['Heading2']))
    if bullets:
        for b in bullets:
            story.append(Paragraph(f"• {b}", styles['Normal']))
    else:
        story.append(Paragraph("No key points available.", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # Add per-source summaries
    story.append(Paragraph("<b>Per-Source Summaries</b>", styles['Heading2']))
    if per_source:
        for s in per_source:
            story.append(Paragraph(f"<b>{s.get('title') or s.get('url')}</b>", styles['Heading3']))
            story.append(Paragraph(s.get('summary') or "No summary.", styles['Normal']))
            story.append(Spacer(1, 0.1*inch))
    else:
        story.append(Paragraph("No per-source summaries available.", styles['Normal']))

    # Add references
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("<b>References</b>", styles['Heading2']))
    if references:
        for r in references:
            story.append(Paragraph(f"<a href='{r.get('url')}'>{r.get('title') or r.get('url')}</a>", styles['Normal']))
    else:
        story.append(Paragraph("No references available.", styles['Normal']))

    doc.build(story)
    buf.seek(0)
    return buf.read()