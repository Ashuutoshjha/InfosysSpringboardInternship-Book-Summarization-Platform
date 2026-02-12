from io import BytesIO

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch


def generate_pdf(summary_text: str, title: str = "Book Summary"):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Heading1"],
        alignment=1  # Center
    )

    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["BodyText"],
        spaceAfter=10
    )

    story = []

    # ---- Title ----
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 0.3 * inch))

    # ---- Content ----
    if any(line.strip().startswith("-") for line in summary_text.split("\n")):
        bullets = []
        for line in summary_text.split("\n"):
            line = line.strip()
            if line.startswith("-"):
                bullets.append(
                    ListItem(
                        Paragraph(line[1:].strip(), body_style)
                    )
                )

        story.append(
            ListFlowable(
                bullets,
                bulletType="bullet",
                leftIndent=20
            )
        )
    else:
        for para in summary_text.split("\n\n"):
            story.append(Paragraph(para, body_style))
            story.append(Spacer(1, 0.2 * inch))

    doc.build(story)
    buffer.seek(0)
    return buffer
