from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx
import joblib
import re
import warnings
from sqlalchemy.orm import Session

from database import get_db, JobAnalysis
from verification import verify_domain, verify_email_match, detect_scam_patterns
from nlp_utils import calculate_resume_match, assess_grammar_quality

warnings.filterwarnings('ignore')

app = FastAPI(title="Advanced Fake Job Detection Platform")

# Load models globally
print("Loading ML models...")
try:
    vectorizer = joblib.load('vectorizer.pkl')
    rf_model = joblib.load('model.pkl')
except Exception as e:
    print(f"Warning: Could not load ML models on startup. {e}")
    vectorizer = None
    rf_model = None

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', '', text)
    return text

class AnalyzeRequest(BaseModel):
    job_text: str
    company_website: str = ""
    company_email: str = ""
    model: str = "llama3:8b"

class ResumeMatchRequest(BaseModel):
    job_text: str
    resume_text: str

@app.get("/api/models")
async def get_models():
    """Fetch available models from local Ollama instance."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get("http://localhost:11434/api/tags", timeout=5.0)
            resp.raise_for_status()
            data = resp.json()
            models = [m["name"] for m in data.get("models", [])]
            return {"models": models}
    except Exception as e:
        return {"models": [], "error": str(e)}

@app.post("/api/analyze")
async def analyze_job(req: AnalyzeRequest, db: Session = Depends(get_db)):
    if not vectorizer or not rf_model:
        raise HTTPException(status_code=500, detail="ML models not loaded")
    
    if not req.job_text.strip():
        raise HTTPException(status_code=400, detail="Job text is empty")
        
    # 1. Verification Checks
    domain_status = verify_domain(req.company_website) if req.company_website else None
    email_status = verify_email_match(req.company_website, req.company_email) if req.company_email and req.company_website else None
    scam_patterns_data = detect_scam_patterns(req.job_text)
    grammar_score = assess_grammar_quality(req.job_text)

    # 2. ML Prediction
    cleaned = clean_text(req.job_text)
    features = vectorizer.transform([cleaned])
    probs = rf_model.predict_proba(features)[0]
    # Assuming class 1 is Fake, class 0 is Real. 
    # RF output: [prob_real, prob_fake]
    ml_confidence = probs[1] * 100

    # 3. Apply Hybrid Scoring Logic
    scam_points_total = scam_patterns_data["points"]
    found_flags = [flag["name"] for flag in scam_patterns_data["flags"]]
    
    if not req.company_website:
        scam_points_total += 15
        found_flags.append("Missing Company Website")
        
    if email_status:
        if email_status.get("is_free"):
            scam_points_total += 10
            found_flags.append("Free/Gmail Recruiter Email")
        if not email_status.get("match") and not email_status.get("is_free"):
            scam_points_total += 15
            found_flags.append("Domain Mismatch")

    # Capped at 100
    final_risk_score = min(100, scam_points_total)

    # 4. Classification Tiers
    if final_risk_score <= 20:
        risk_level = "SAFE"
    elif final_risk_score <= 40:
        risk_level = "LOW RISK"
    elif final_risk_score <= 60:
        risk_level = "MEDIUM RISK"
    elif final_risk_score <= 80:
        risk_level = "HIGH RISK"
    else:
        risk_level = "CRITICAL RISK"

    # 5. Final Prediction Logic
    prediction = "REAL"
    
    if final_risk_score >= 60:
        prediction = "FAKE"
    elif len(found_flags) >= 3:
        prediction = "FAKE"
    elif "Verification/Registration Fee" in found_flags:
        prediction = "FAKE"
    elif "Guaranteed Placement" in found_flags:
        prediction = "FAKE"
    elif ml_confidence > 50:
        prediction = "FAKE"

    # 6. Save to DB
    title = req.job_text[:50].replace('\n', ' ') + "..."
    new_job = JobAnalysis(
        title=title,
        company_name=req.company_website if req.company_website else "Unknown",
        is_fake=(prediction == "FAKE"),
        confidence=ml_confidence,
        risk_level=risk_level
    )
    db.add(new_job)
    db.commit()

    # 7. Ask Ollama for an explanation
    context = ""
    if found_flags:
        context += f"I also detected these scam patterns: {', '.join(found_flags)}.\n"

    if prediction == "FAKE":
        prompt = (f"The following job posting has been flagged as highly likely to be FAKE (Fraudulent). "
                  f"{context}"
                  f"Please analyze it and explain the key red flags or suspicious elements. "
                  f"Try to highlight specific sentences if possible. "
                  f"Keep the explanation professional and easy to read.\n\n"
                  f"Job Posting:\n{req.job_text}")
    else:
        prompt = (f"The following job posting has been classified as REAL (Legitimate). "
                  f"Please analyze it and briefly explain why it appears to be a legitimate, standard job posting, "
                  f"highlighting the green flags. Keep it concise.\n\n"
                  f"Job Posting:\n{req.job_text}")

    explanation = "Could not generate explanation."
    try:
        async with httpx.AsyncClient() as client:
            ollama_payload = {
                "model": req.model,
                "prompt": prompt,
                "stream": False
            }
            resp = await client.post("http://localhost:11434/api/generate", json=ollama_payload, timeout=60.0)
            resp.raise_for_status()
            explanation = resp.json().get("response", "").strip()
    except Exception as e:
        explanation = f"Error connecting to Ollama: {str(e)}."

    return {
        "prediction": prediction,
        "final_risk_score": final_risk_score,
        "risk_level": risk_level,
        "ml_confidence": round(ml_confidence, 2),
        "scam_patterns_found": len(found_flags),
        "detailed_red_flags": found_flags,
        "domain_verified": domain_status.get("exists") if domain_status else None,
        "email_verified": email_status.get("match") if email_status else None,
        "grammar_score": grammar_score,
        "explanation": explanation
    }

@app.post("/api/match_resume")
async def match_resume(req: ResumeMatchRequest):
    score = calculate_resume_match(req.job_text, req.resume_text)
    return {"match_score": score}

@app.get("/api/analytics")
def get_analytics(db: Session = Depends(get_db)):
    total_jobs = db.query(JobAnalysis).count()
    fake_jobs = db.query(JobAnalysis).filter(JobAnalysis.is_fake == True).count()
    real_jobs = total_jobs - fake_jobs
    
    high_risk = db.query(JobAnalysis).filter(JobAnalysis.risk_level == "High").count()
    medium_risk = db.query(JobAnalysis).filter(JobAnalysis.risk_level == "Medium").count()
    low_risk = db.query(JobAnalysis).filter(JobAnalysis.risk_level == "Low").count()

    return {
        "total": total_jobs,
        "fake": fake_jobs,
        "real": real_jobs,
        "risk_levels": {
            "High": high_risk,
            "Medium": medium_risk,
            "Low": low_risk
        }
    }

app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
