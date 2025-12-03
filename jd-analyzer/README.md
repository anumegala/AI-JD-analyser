# AI Job Description Analyzer (Python + Streamlit)

Analyze any job description (JD), extract skills, compare with your skills, and get a Match Score with missing skills + suggestions.

## 1) Setup
```bash
cd jd-analyzer
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## 2) Run the UI
```bash
streamlit run src/app_streamlit.py
```

Paste a JD (you can try `data/sample_jd.txt`) and enter your skills like:
`Python, SQL, Django, HTML, CSS`

## 3) Optional: Run the API
```bash
uvicorn src.api:app --reload
# POST to http://127.0.0.1:8000/analyze
```

## 4) Customize
- Add skills / aliases / weights in `src/skills_db.py`.
- Tweak scoring in `compare_with_resume` inside `src/analyzer.py`.

---
**Note:** This is a heuristic extractor (keywords + fuzzy matching + NLP). It does not guarantee accuracy.
