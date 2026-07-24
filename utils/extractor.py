import re
from utils.skills import SKILLS
 
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d{1,3}[-.\s]?)?(\d{10}|\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})")
YEARS_EXP_RE = re.compile(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s*(?:of)?\s*experience", re.IGNORECASE)
 
 
def extract_email(text):
    match = EMAIL_RE.search(text)
    return match.group(0) if match else None
 
 
def extract_phone(text):
    match = PHONE_RE.search(text)
    return match.group(0).strip() if match else None
 
 
def guess_name(text, filename):
    """Best-effort: resumes usually start with the candidate's name on the
    first non-empty line. Falls back to the filename if that line looks
    wrong (too long, has an @ sign, etc.)."""
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if "@" in line or any(ch.isdigit() for ch in line):
            break
        if 2 <= len(line.split()) <= 4 and len(line) < 50:
            return line.title()
        break
    return filename.rsplit(".", 1)[0].replace("_", " ").replace("-", " ").title()
 
 
def extract_years_experience(text):
    matches = YEARS_EXP_RE.findall(text)
    if not matches:
        return 0.0
    return max(float(m) for m in matches)
 
 
def extract_skills(text):
    text_lower = text.lower()
    found = set()
    for skill in SKILLS:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill.lower()) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, text_lower):
            found.add(skill)
    return sorted(found)
 
 
def build_candidate_profile(text, filename):
    return {
        "name": guess_name(text, filename),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "years_experience": extract_years_experience(text),
        "skills": extract_skills(text),
        "raw_text": text,
    }
