import spacy
import docx
import re

nlp = spacy.load('en_core_web_sm')


# -------------------------------
# 🔹 DOCX TEXT EXTRACTION
# -------------------------------
def extract_text_from_docx(docx_file):
    doc = docx.Document(docx_file)
    return "\n".join([para.text for para in doc.paragraphs])


# -------------------------------
# 🔹 CLEAN TEXT
# -------------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s\n]', ' ', text)
    return text


# -------------------------------
# 🔹 SECTION DETECTION
# -------------------------------
SECTION_KEYWORDS = {
    "skills": ['skills', 'technical skills', 'core skills', 'competencies'],
    "experience": ['experience', 'work experience', 'professional experience', 'employment'],
    "education": ['education', 'academic', 'qualification', 'degree']
}


def extract_sections(text):
    lines = text.split('\n')

    sections = {
        "skills": [],
        "experience": [],
        "education": []
    }

    current_section = None

    for line in lines:
        line_clean = line.strip().lower()

        # Detect section start
        for section, keywords in SECTION_KEYWORDS.items():
            if any(k in line_clean for k in keywords):
                current_section = section
                break

        # Detect new section (generic headings)
        if re.match(r'^[A-Z][A-Za-z\s]{2,}$', line.strip()) and line_clean not in sum(SECTION_KEYWORDS.values(), []):
            current_section = None

        # Add content
        if current_section and line_clean:
            sections[current_section].append(line_clean)

    return {
        "skills": " ".join(sections["skills"]),
        "experience": " ".join(sections["experience"]),
        "education": " ".join(sections["education"])
    }


# -------------------------------
# 🔹 MAIN PARSER
# -------------------------------
def parse_resume(resume_text):
    doc = nlp(resume_text)

    cleaned_text = clean_text(resume_text)

    sections = extract_sections(resume_text)

    skills = sections["skills"]
    experience = sections["experience"]
    education = sections["education"]

    # 🔥 Strong fallback (IMPORTANT)
    if len(skills.split()) < 5:
        skills = cleaned_text

    if len(experience.split()) < 5:
        experience = cleaned_text

    if len(education.split()) < 5:
        education = cleaned_text

    return {
        'skills': skills,
        'experience': experience,
        'education': education,
        'entities': [ent.text.lower() for ent in doc.ents],
        'full_text': cleaned_text
    }