import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# -------------------------------
# 🔹 TEXT CLEANING
# -------------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    return text


# -------------------------------
# 🔹 SIMILARITY (FAST + GOOD)
# -------------------------------
def calculate_similarity(text1, text2):
    if not text1 or not text2:
        return 0

    text1 = clean_text(text1)
    text2 = clean_text(text2)

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([text1, text2])

    similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
    return similarity * 100


# -------------------------------
# 🔹 STRUCTURE CHECK
# -------------------------------
def check_resume_structure(resume_text):
    sections = {
        'contact': False,
        'summary': False,
        'skills': False,
        'experience': False,
        'education': False,
        'projects': False
    }

    keywords = {
        'contact': ['email', 'phone', 'contact'],
        'summary': ['summary', 'objective', 'profile'],
        'skills': ['skills', 'technologies'],
        'experience': ['experience', 'work'],
        'education': ['education', 'degree'],
        'projects': ['projects', 'portfolio']
    }

    lines = resume_text.lower().split('\n')

    for line in lines:
        for section, words in keywords.items():
            if any(word in line for word in words):
                sections[section] = True

    score = (sum(sections.values()) / len(sections)) * 100
    return score, sections


# -------------------------------
# 🔹 KEYWORD MATCH
# -------------------------------
def keyword_match(resume_text, job_keywords):
    resume_words = set(clean_text(resume_text).split())
    job_words = set([w.lower() for w in job_keywords])

    if not job_words:
        return 0

    matched = resume_words & job_words
    return (len(matched) / len(job_words)) * 100


# -------------------------------
# 🔹 MAIN SCORING FUNCTION
# -------------------------------
def score_resume(resume_data, job_description_data):
    full_text = resume_data.get('full_text', '')

    # Individual scores
    entity_score = keyword_match(full_text, job_description_data.get('keywords', []))

    skills_score = calculate_similarity(
        resume_data.get('skills', ''),
        job_description_data.get('skills', '')
    )

    experience_score = calculate_similarity(
        resume_data.get('experience', ''),
        job_description_data.get('experience', '')
    )

    education_score = calculate_similarity(
        resume_data.get('education', ''),
        job_description_data.get('education', '')
    )

    structure_score, sections = check_resume_structure(full_text)

    # 🔥 FINAL ATS SCORE
    total_score = round(
        entity_score * 0.3 +
        skills_score * 0.25 +
        experience_score * 0.2 +
        education_score * 0.15 +
        structure_score * 0.1
    , 2)

    return {
        "total_score": total_score,
        "entity_score": round(entity_score, 2),
        "skills_score": round(skills_score, 2),
        "experience_score": round(experience_score, 2),
        "education_score": round(education_score, 2),
        "structure_score": round(structure_score, 2),
        "sections": sections
    }


# -------------------------------
# 🔹 FEEDBACK SYSTEM (SMART)
# -------------------------------
def generate_feedback(resume_data, job_description_data):
    feedback = []

    resume_text = resume_data.get("full_text", "").lower()
    job_keywords = set([k.lower() for k in job_description_data.get("keywords", [])])

    resume_words = set(resume_text.split())

    # 🔥 Missing keywords
    missing_keywords = list(job_keywords - resume_words)

    if missing_keywords:
        feedback.append(f"Missing important keywords: {', '.join(missing_keywords[:10])}")

    return feedback, missing_keywords