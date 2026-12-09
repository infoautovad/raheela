import io
import json
import re
import zipfile
from xml.etree import ElementTree

from pypdf import PdfReader

SKILL_BANK = [
    "Python", "Flask", "SQL", "Git", "REST APIs", "Docker", "AWS", "JavaScript",
    "React", "CSS", "Excel", "Power BI", "TensorFlow", "MLOps", "Selenium",
    "Testing", "CI/CD", "Unit Testing",
]
TARGET_SKILLS = ["Docker", "AWS", "Unit Testing", "CI/CD", "REST APIs"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def valid_email(value: str) -> bool:
    return bool(EMAIL_RE.match(value or ""))


def valid_password(value: str) -> bool:
    return bool(value) and len(value) >= 8 and any(ch.isdigit() for ch in value)


def skill_list(value: str) -> list[str]:
    return [part.strip() for part in (value or "").split(",") if part.strip()]


def match_score(user_skills: list[str], job_skills: list[str]) -> int:
    if not job_skills:
        return 40
    owned = {skill.lower() for skill in user_skills}
    hits = sum(1 for skill in job_skills if skill.lower() in owned)
    return min(99, 40 + round(55 * hits / len(job_skills)))


def extract_text(filename: str, data: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    if lower.endswith(".docx"):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            xml = archive.read("word/document.xml")
        root = ElementTree.fromstring(xml)
        parts = [node.text or "" for node in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")]
        return "\n".join(part for part in parts if part).strip()
    raise ValueError("Only PDF and DOCX files are supported.")


def _education_line(text: str) -> str:
    for line in text.splitlines():
        cleaned = " ".join(line.split())
        if re.search(r"b\.?\s?tech|bachelor|b\.?\s?e|m\.?\s?tech|degree|university|college", cleaned, re.I):
            return cleaned[:160]
    return "Education section not detected"


def _rewrite(text: str) -> tuple[str, str]:
    compact = " ".join(text.split())
    snippet = compact[:280] or "Responsible for working on projects and helping the team."
    improved = snippet
    replacements = (
        ("Responsible for developing", "Developed"),
        ("Responsible for working", "Built"),
        ("Responsible for", "Delivered"),
        ("responsible for", "delivered"),
        ("Worked on", "Built"),
        ("worked on", "built"),
        ("Helped the team", "Partnered with the team"),
        ("helped with", "improved"),
    )
    for old, new in replacements:
        improved = improved.replace(old, new)
    if improved == snippet:
        improved = "Delivered measurable results: " + snippet[0].lower() + snippet[1:]
    return snippet, improved


def analyze_text(text: str, job_skills: list[str] | None = None) -> dict:
    lowered = text.lower()
    found = [skill for skill in SKILL_BANK if skill.lower() in lowered]
    missing = [skill for skill in TARGET_SKILLS if skill.lower() not in lowered]
    has_numbers = bool(re.search(r"\d", text))
    has_contact = "@" in text or bool(re.search(r"\b\d{10}\b", text))
    score = 25
    score += min(35, len(found) * 7)
    score += 15 if len(text) > 500 else 5 if len(text) > 180 else 0
    score += 10 if has_numbers else 0
    score += 8 if has_contact else 0
    score += 7 if "education" in lowered or "b.tech" in lowered or "bachelor" in lowered else 0
    score = max(20, min(98, score))
    ats = score
    if not has_contact:
        ats = max(15, ats - 12)
    if len(text) < 180:
        ats = max(15, ats - 10)
    pool = job_skills or TARGET_SKILLS
    jd = match_score(found, pool)
    strengths = []
    if found:
        strengths.append("Relevant skills are present: " + ", ".join(found[:4]) + ".")
    if has_numbers:
        strengths.append("The resume includes measurable details.")
    if len(text) > 500:
        strengths.append("The resume has enough detail for a recruiter to scan.")
    if not strengths:
        strengths.append("A resume file is on record and ready to improve.")
    weaknesses = []
    if not has_numbers:
        weaknesses.append("No measurable results yet.")
    if missing:
        weaknesses.append("Missing keywords recruiters search for.")
    if len(text) < 180:
        weaknesses.append("The resume text is too short.")
    if not weaknesses:
        weaknesses.append("The summary could still be more specific to one role.")
    tips = [
        "Add numbers to each project (users, speed, accuracy).",
        "Rewrite the summary for one target role.",
    ]
    if missing:
        tips.append("Add these skills if you have them: " + ", ".join(missing) + ".")
    before, after = _rewrite(text)
    keywords = [f'Add "{skill}"' for skill in missing] or ['Replace "worked on" with "built"']
    grammar = []
    if "responsible for" in lowered:
        grammar.append('"Responsible for developing" → "Developed"')
    grammar.append("Use consistent past tense in experience bullets.")
    return {
        "score": score,
        "ats": ats,
        "jd": jd,
        "skills": found,
        "education": _education_line(text),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "missing": missing,
        "tips": tips,
        "keywords": keywords,
        "grammar": grammar,
        "before": before,
        "after": after,
    }


def jd_match(text: str, job_description: str, current: dict) -> dict:
    words = {word for word in re.findall(r"[a-zA-Z][a-zA-Z+#.]{2,}", job_description.lower())}
    stop = {"the", "and", "for", "with", "you", "your", "our", "are", "this", "that", "from", "will", "job", "role"}
    words -= stop
    if not words:
        score = current.get("jd", 0)
    else:
        lowered = text.lower()
        hits = sum(1 for word in words if word in lowered)
        score = max(8, min(99, round(100 * hits / len(words))))
    updated = dict(current)
    updated["jd"] = score
    missing_words = sorted(word for word in words if word not in text.lower())[:6]
    if missing_words:
        updated["keywords"] = [f'Add "{word}"' for word in missing_words]
    return updated


def cover_letter(name: str, tone: str, job: dict, skills: list[str]) -> dict:
    skill_text = ", ".join(skills[:4] or job["skills"][:3])
    company = job["company"]
    title = job["title"]
    openings = {
        "Friendly": f"Hello {company} team,",
        "Confident": f"Dear {company} hiring team,",
        "Professional": f"Dear {company} hiring team,",
    }
    middles = {
        "Friendly": (
            f"I would love to be considered for the {title} role. I enjoy working with {skill_text}, "
            f"and I have used those skills to ship work other people can rely on."
        ),
        "Confident": (
            f"I am applying for the {title} role because my work with {skill_text} matches what you need. "
            "I can point to projects where those skills produced a clear result."
        ),
        "Professional": (
            f"I am writing to apply for the {title} position. My experience with {skill_text} "
            "lines up with the requirements, and I have used these skills to deliver measurable results."
        ),
    }
    tone_key = tone if tone in openings else "Professional"
    letter = (
        f"{openings[tone_key]}\n\n"
        f"{middles[tone_key]}\n\n"
        f"I would welcome the chance to discuss how I can contribute to {company}.\n\n"
        f"Sincerely,\n{name}"
    )
    message = f"Hi, I just applied for the {title} position and would love to connect about the role."
    primary = (job["skills"] or ["your core stack"])[0]
    secondary = job["skills"][1] if len(job["skills"]) > 1 else "system"
    questions = [
        f"Tell us about a project using {primary}.",
        f"How would you debug a slow {secondary} workflow?",
        "Describe a time you handled a tight deadline.",
        f"Why do you want to work at {company}?",
    ]
    return {"letter": letter, "message": message, "questions": questions}


def loads_skills(raw: str) -> list[str]:
    try:
        value = json.loads(raw or "[]")
    except json.JSONDecodeError:
        return []
    return value if isinstance(value, list) else []
