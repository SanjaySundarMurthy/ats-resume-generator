"""PDF Resume Generator using ReportLab — ATS-optimized clean layout."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from ..models import ResumeData


def generate_pdf(resume: ResumeData, output_path: str) -> str:
    """Generate an ATS-optimized PDF resume."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )

    styles = _create_styles()
    story = []

    # Header — Name and Contact
    _add_header(story, resume, styles)

    # Professional Summary
    if resume.summary:
        _add_section_header(story, "PROFESSIONAL SUMMARY", styles)
        story.append(Paragraph(resume.summary, styles["body"]))
        story.append(Spacer(1, 6))

    # Work Experience
    if resume.experience:
        _add_section_header(story, "WORK EXPERIENCE", styles)
        for i, exp in enumerate(resume.experience):
            _add_experience(story, exp, styles)
            if i < len(resume.experience) - 1:
                story.append(Spacer(1, 4))

    # Skills
    if resume.skills:
        _add_section_header(story, "TECHNICAL SKILLS", styles)
        _add_skills(story, resume, styles)

    # Certifications
    if resume.certifications:
        _add_section_header(story, "CERTIFICATIONS", styles)
        for cert in resume.certifications:
            cert_text = f"<b>{cert.name}</b>"
            if cert.issuer:
                cert_text += f" — {cert.issuer}"
            if cert.date:
                cert_text += f" ({cert.date})"
            story.append(Paragraph(cert_text, styles["body"]))

    # Projects
    if resume.projects:
        _add_section_header(story, "PROJECTS", styles)
        for proj in resume.projects:
            proj_title = f"<b>{proj.name}</b>"
            if proj.url:
                proj_title += f" | {proj.url}"
            story.append(Paragraph(proj_title, styles["exp_title"]))
            if proj.description:
                story.append(Paragraph(proj.description, styles["body"]))
            for highlight in proj.highlights:
                story.append(Paragraph(f"• {highlight}", styles["bullet"]))

    # Education
    if resume.education:
        _add_section_header(story, "EDUCATION", styles)
        for edu in resume.education:
            edu_text = f"<b>{edu.degree}"
            if edu.field_of_study:
                edu_text += f" in {edu.field_of_study}"
            edu_text += f"</b> — {edu.institution}"
            if edu.graduation_date:
                edu_text += f" ({edu.graduation_date})"
            if edu.gpa:
                edu_text += f" | GPA: {edu.gpa}"
            story.append(Paragraph(edu_text, styles["body"]))
            if edu.honors:
                story.append(Paragraph(
                    "Honors: " + ", ".join(edu.honors), styles["body_small"]
                ))

    # Languages
    if resume.languages:
        _add_section_header(story, "LANGUAGES", styles)
        story.append(Paragraph(
            " | ".join(resume.languages), styles["body"]
        ))

    doc.build(story)
    return str(path)


def _create_styles() -> dict[str, ParagraphStyle]:
    """Create ATS-friendly paragraph styles."""
    base = getSampleStyleSheet()
    styles: dict[str, ParagraphStyle] = {}

    # ATS-friendly font: Helvetica (clean, sans-serif, universally supported)
    font = "Helvetica"
    font_bold = "Helvetica-Bold"

    styles["name"] = ParagraphStyle(
        "Name", parent=base["Normal"],
        fontName=font_bold, fontSize=18, leading=22,
        alignment=TA_LEFT, spaceAfter=2,
    )

    styles["contact"] = ParagraphStyle(
        "Contact", parent=base["Normal"],
        fontName=font, fontSize=9, leading=12,
        alignment=TA_LEFT, textColor=colors.HexColor("#444444"),
    )

    styles["section_header"] = ParagraphStyle(
        "SectionHeader", parent=base["Normal"],
        fontName=font_bold, fontSize=11, leading=14,
        spaceBefore=10, spaceAfter=4,
        textColor=colors.HexColor("#1a1a1a"),
        borderWidth=0, borderPadding=0,
    )

    styles["exp_title"] = ParagraphStyle(
        "ExpTitle", parent=base["Normal"],
        fontName=font_bold, fontSize=10, leading=13,
        spaceAfter=1,
    )

    styles["exp_meta"] = ParagraphStyle(
        "ExpMeta", parent=base["Normal"],
        fontName=font, fontSize=9, leading=11,
        textColor=colors.HexColor("#555555"),
        spaceAfter=3,
    )

    styles["bullet"] = ParagraphStyle(
        "Bullet", parent=base["Normal"],
        fontName=font, fontSize=9.5, leading=12,
        leftIndent=12, spaceAfter=2,
    )

    styles["body"] = ParagraphStyle(
        "Body", parent=base["Normal"],
        fontName=font, fontSize=9.5, leading=12,
        spaceAfter=3,
    )

    styles["body_small"] = ParagraphStyle(
        "BodySmall", parent=base["Normal"],
        fontName=font, fontSize=8.5, leading=11,
        textColor=colors.HexColor("#555555"),
    )

    styles["skill_cat"] = ParagraphStyle(
        "SkillCat", parent=base["Normal"],
        fontName=font_bold, fontSize=9, leading=11,
    )

    styles["skill_list"] = ParagraphStyle(
        "SkillList", parent=base["Normal"],
        fontName=font, fontSize=9, leading=11,
    )

    return styles


def _add_header(
    story: list, resume: ResumeData, styles: dict[str, ParagraphStyle]
) -> None:
    """Add name and contact info header."""
    story.append(Paragraph(resume.contact.name, styles["name"]))

    # Build contact line
    contact_parts = []
    if resume.contact.email:
        contact_parts.append(resume.contact.email)
    if resume.contact.phone:
        contact_parts.append(resume.contact.phone)
    if resume.contact.location:
        contact_parts.append(resume.contact.location)

    if contact_parts:
        story.append(Paragraph(" | ".join(contact_parts), styles["contact"]))

    # Links line
    link_parts = []
    if resume.contact.linkedin:
        link_parts.append(resume.contact.linkedin)
    if resume.contact.github:
        link_parts.append(resume.contact.github)
    if resume.contact.website:
        link_parts.append(resume.contact.website)
    if resume.contact.portfolio:
        link_parts.append(resume.contact.portfolio)

    if link_parts:
        story.append(Paragraph(" | ".join(link_parts), styles["contact"]))

    story.append(Spacer(1, 6))


def _add_section_header(
    story: list, title: str, styles: dict[str, ParagraphStyle]
) -> None:
    """Add a section header with horizontal line."""
    # Horizontal rule using a thin table
    line_data = [[""]]
    line_table = Table(line_data, colWidths=["100%"])
    line_table.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.5, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, 0), 0),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
    ]))
    story.append(line_table)
    story.append(Paragraph(title, styles["section_header"]))


def _add_experience(story: list, exp, styles: dict[str, ParagraphStyle]) -> None:
    """Add a single work experience entry."""
    title_text = f"<b>{exp.title}</b> | {exp.company}"
    story.append(Paragraph(title_text, styles["exp_title"]))

    meta_parts = []
    if exp.location:
        meta_parts.append(exp.location)
    date_str = exp.start_date
    if exp.end_date:
        date_str += f" – {exp.end_date}"
    meta_parts.append(date_str)

    story.append(Paragraph(" | ".join(meta_parts), styles["exp_meta"]))

    for bullet in exp.bullets:
        story.append(Paragraph(f"• {bullet}", styles["bullet"]))

    if exp.technologies:
        tech_text = (
            f"<i>Technologies: {', '.join(exp.technologies)}</i>"
        )
        story.append(Paragraph(tech_text, styles["body_small"]))


def _add_skills(
    story: list, resume: ResumeData, styles: dict[str, ParagraphStyle]
) -> None:
    """Add skills section as category: skills format."""
    for group in resume.skills:
        skill_text = (
            f"<b>{group.category}:</b> {', '.join(group.skills)}"
        )
        story.append(Paragraph(skill_text, styles["body"]))
