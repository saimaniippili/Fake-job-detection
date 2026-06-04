from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

def calculate_resume_match(job_text: str, resume_text: str):
    """
    Calculates the match score between a job description and a resume
    using TF-IDF Cosine Similarity.
    """
    if not job_text or not resume_text:
        return 0.0
        
    documents = [job_text, resume_text]
    tfidf = TfidfVectorizer(stop_words='english')
    
    try:
        tfidf_matrix = tfidf.fit_transform(documents)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(similarity * 100, 2)
    except Exception as e:
        return 0.0

def assess_grammar_quality(text: str):
    """
    A basic heuristic to simulate a grammar and professional quality score.
    In a real-world scenario, this could use LanguageTool API or a deep learning model.
    """
    if not text:
        return 0
        
    score = 100
    
    # Penalty for excessive capitalization (often seen in scams)
    caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if len(text) > 0 else 0
    if caps_ratio > 0.15:
        score -= 20
        
    # Penalty for excessive exclamation marks
    exclamation_count = text.count('!')
    if exclamation_count > 5:
        score -= min(30, exclamation_count * 2)
        
    # Reward for good length (not too short)
    if len(text.split()) < 50:
        score -= 40
        
    return max(0, score)
