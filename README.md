<h1 align="center">Advanced AI Fake Job Detector </h1>

<p align="center">
  <img src="https://img.shields.io/badge/Model-Random%20Forest-10b981?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Random Forest" />
  <img src="https://img.shields.io/badge/Explainable%20AI-Ollama%20(Llama%203)-3b82f6?style=for-the-badge&logo=meta&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/NLP-spaCy%20%26%20TF--IDF-fbbf24?style=for-the-badge" alt="NLP" />
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
</p>

<p align="center">
An enterprise-grade hybrid scoring engine designed to detect fraudulent job postings using a combination of Machine Learning, hardcoded Scam Pattern Rules, Domain Verification, and Explainable AI.
</p>

---

##  Features

- **Hybrid Scoring Engine**: Overrides ML confidence when critical scam patterns (like upfront fees or WhatsApp-only communication) are detected.
- **Explainable AI (XAI)**: Connects to a local Ollama instance to generate human-readable explanations of exactly *why* a job is flagged as real or fake.
- **Company Verification**: Automatically pings company website URLs and verifies if recruiter emails match the official corporate domain.
- **Resume Matcher**: Instantly calculates a TF-IDF Cosine Similarity score between your resume and a job description.
- **Analytics Dashboard**: Visualizes the dataset (Real vs Fake, Risk Levels) using Chart.js.

##  Demo Video



https://github.com/user-attachments/assets/786441c6-2de1-4ea2-8ae0-7f55fda80ca2






##  Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy (SQLite)
- **Frontend**: HTML5, CSS3 (Glassmorphism UI), Vanilla JavaScript, Chart.js
- **Machine Learning**: `scikit-learn` (Random Forest, TfidfVectorizer)
- **LLM/Generative AI**: `Ollama` (local llama3 model execution)

##  How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/saimaniippili/Fake-job-detection.git
   cd Fake-job-detection
   ```

2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: Ensure you have `scikit-learn`, `fastapi`, `uvicorn`, `httpx`, `sqlalchemy`, `pandas`, and `spacy` installed)*

3. **Install Ollama & pull the model:**
   Download [Ollama](https://ollama.com/) and run:
   ```bash
   ollama run llama3:8b
   ```

4. **Start the backend server:**
   Double click the `start_server.bat` file, or run:
   ```bash
   python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Open the Web UI:**
   Visit `http://localhost:8000` in your browser.

##  Hybrid Scoring Engine Logic

The engine generates a **Final Risk Score (0-100)** based on a combination of:
* **ML Confidence** (Trained on 17k job postings)
* **Scam Pattern Penalties** (+40 points for upfront fees, +25 points for guaranteed placement, etc.)
* **Domain Trust** (+15 points if the website doesn't exist)
* **Email Trust** (+10 points for free emails like Gmail, +15 for corporate domain mismatches)

Jobs scoring above 60 are automatically classified as `FAKE`.

##  License
This project is open-source and available under the MIT License.
