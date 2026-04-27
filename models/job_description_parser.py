import spacy
import re

nlp = spacy.load('en_core_web_sm')


# -------------------------------
# 🔹 CLEAN TEXT
# -------------------------------
def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    return text


# -------------------------------
# 🔹 KEYWORD EXTRACTION
# -------------------------------
def extract_keywords(text):
    doc = nlp(text)

    keywords = set()
    for token in doc:
        if (
            token.pos_ in {'NOUN', 'PROPN', 'ADJ'} and
            not token.is_stop and
            len(token.text) > 2
        ):
            keywords.add(token.lemma_.lower())

    return keywords


# -------------------------------
# 🔹 MAIN PARSER
# -------------------------------
def parse_job_description(
    job_description_text,
    job_responsibilities_text,
    job_experience_text,
    job_skills_text,
    job_education_text
):

    # 🔥 Combine everything
    combined_text = " ".join([
        job_description_text or "",
        job_responsibilities_text or "",
        job_experience_text or "",
        job_skills_text or "",
        job_education_text or ""
    ])

    combined_text = clean_text(combined_text)

    # 🔥 Extract keywords
    keywords = extract_keywords(combined_text)

    # 🔥 Fallbacks (VERY IMPORTANT)
    skills = clean_text(job_skills_text) if job_skills_text else combined_text
    experience = clean_text(job_experience_text) if job_experience_text else combined_text
    education = clean_text(job_education_text) if job_education_text else combined_text

    return {
        'skills': skills,
        'experience': experience,
        'education': education,
        'keywords': keywords,
        'full_text': combined_text
    }