from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
 
from utils.extractor import extract_skills
 
SIMILARITY_WEIGHT = 0.6
SKILL_WEIGHT = 0.4
 
 
def rank_candidates(job_description, candidates):
    """
    candidates: list of dicts from extractor.build_candidate_profile
    Returns the same list, each augmented with 'similarity_score',
    'skill_match_score', 'final_score', 'matched_skills', 'missing_skills',
    sorted by final_score descending.
    """
    required_skills = set(extract_skills(job_description))
 
    corpus = [job_description] + [c["raw_text"] for c in candidates]
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(corpus)
 
    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]
    similarities = cosine_similarity(jd_vector, resume_vectors).flatten()
 
    for candidate, sim in zip(candidates, similarities):
        candidate_skills = set(candidate["skills"])
        matched = required_skills & candidate_skills
        missing = required_skills - candidate_skills
 
        skill_score = (len(matched) / len(required_skills)) if required_skills else 0.0
 
        final = (SIMILARITY_WEIGHT * sim + SKILL_WEIGHT * skill_score) * 100
 
        candidate["similarity_score"] = round(sim * 100, 1)
        candidate["skill_match_score"] = round(skill_score * 100, 1)
        candidate["final_score"] = round(final, 1)
        candidate["matched_skills"] = sorted(matched)
        candidate["missing_skills"] = sorted(missing)
 
    candidates.sort(key=lambda c: c["final_score"], reverse=True)
    for i, c in enumerate(candidates, start=1):
        c["rank"] = i
 
    return candidates