"""YAML/JSON resume parser."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .models import (
    Certification,
    ContactInfo,
    Education,
    Experience,
    Project,
    ResumeData,
    SkillGroup,
)


def parse_resume_file(file_path: str) -> ResumeData:
    """Parse a YAML or JSON resume file into ResumeData."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Resume file not found: {file_path}")

    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError("Resume file must contain a YAML/JSON object at the top level.")

    return parse_resume_dict(data)


def parse_resume_dict(data: dict[str, Any]) -> ResumeData:
    """Parse a dictionary into ResumeData."""
    resume = ResumeData()

    # Contact info
    contact_data = data.get("contact", {})
    resume.contact = ContactInfo(
        name=contact_data.get("name", ""),
        email=contact_data.get("email", ""),
        phone=contact_data.get("phone", ""),
        location=contact_data.get("location", ""),
        linkedin=contact_data.get("linkedin", ""),
        github=contact_data.get("github", ""),
        website=contact_data.get("website", ""),
        portfolio=contact_data.get("portfolio", ""),
    )

    # Summary
    resume.summary = data.get("summary", "")

    # Target role
    resume.target_role = data.get("target_role", "")
    resume.years_of_experience = data.get("years_of_experience", 0)

    # Experience
    for exp_data in data.get("experience", []):
        exp = Experience(
            company=exp_data.get("company", ""),
            title=exp_data.get("title", ""),
            location=exp_data.get("location", ""),
            start_date=exp_data.get("start_date", ""),
            end_date=exp_data.get("end_date", "Present"),
            bullets=exp_data.get("bullets", []),
            technologies=exp_data.get("technologies", []),
        )
        resume.experience.append(exp)

    # Education
    for edu_data in data.get("education", []):
        edu = Education(
            institution=edu_data.get("institution", ""),
            degree=edu_data.get("degree", ""),
            field_of_study=edu_data.get("field_of_study", ""),
            graduation_date=edu_data.get("graduation_date", ""),
            gpa=edu_data.get("gpa", ""),
            honors=edu_data.get("honors", []),
        )
        resume.education.append(edu)

    # Skills
    for skill_data in data.get("skills", []):
        group = SkillGroup(
            category=skill_data.get("category", "Other"),
            skills=skill_data.get("skills", []),
        )
        resume.skills.append(group)

    # Certifications
    for cert_data in data.get("certifications", []):
        cert = Certification(
            name=cert_data.get("name", ""),
            issuer=cert_data.get("issuer", ""),
            date=cert_data.get("date", ""),
            credential_id=cert_data.get("credential_id", ""),
            url=cert_data.get("url", ""),
        )
        resume.certifications.append(cert)

    # Projects
    for proj_data in data.get("projects", []):
        proj = Project(
            name=proj_data.get("name", ""),
            description=proj_data.get("description", ""),
            url=proj_data.get("url", ""),
            technologies=proj_data.get("technologies", []),
            highlights=proj_data.get("highlights", []),
        )
        resume.projects.append(proj)

    # Languages
    resume.languages = data.get("languages", [])

    return resume


def resume_to_dict(resume: ResumeData) -> dict[str, Any]:
    """Convert ResumeData back to a dictionary for YAML export."""
    data: dict[str, Any] = {}

    data["contact"] = {
        "name": resume.contact.name,
        "email": resume.contact.email,
        "phone": resume.contact.phone,
        "location": resume.contact.location,
        "linkedin": resume.contact.linkedin,
        "github": resume.contact.github,
        "website": resume.contact.website,
        "portfolio": resume.contact.portfolio,
    }

    data["summary"] = resume.summary
    data["target_role"] = resume.target_role
    data["years_of_experience"] = resume.years_of_experience

    data["experience"] = []
    for exp in resume.experience:
        data["experience"].append({
            "company": exp.company,
            "title": exp.title,
            "location": exp.location,
            "start_date": exp.start_date,
            "end_date": exp.end_date,
            "bullets": exp.bullets,
            "technologies": exp.technologies,
        })

    data["education"] = []
    for edu in resume.education:
        data["education"].append({
            "institution": edu.institution,
            "degree": edu.degree,
            "field_of_study": edu.field_of_study,
            "graduation_date": edu.graduation_date,
            "gpa": edu.gpa,
            "honors": edu.honors,
        })

    data["skills"] = []
    for group in resume.skills:
        data["skills"].append({
            "category": group.category,
            "skills": group.skills,
        })

    data["certifications"] = []
    for cert in resume.certifications:
        data["certifications"].append({
            "name": cert.name,
            "issuer": cert.issuer,
            "date": cert.date,
            "credential_id": cert.credential_id,
            "url": cert.url,
        })

    data["projects"] = []
    for proj in resume.projects:
        data["projects"].append({
            "name": proj.name,
            "description": proj.description,
            "url": proj.url,
            "technologies": proj.technologies,
            "highlights": proj.highlights,
        })

    data["languages"] = resume.languages

    return data


def export_resume_yaml(resume: ResumeData, output_path: str) -> str:
    """Export ResumeData as YAML file."""
    data = resume_to_dict(resume)
    path = Path(output_path)
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(
            data,
            f,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
            width=120,
        )
    return str(path)
