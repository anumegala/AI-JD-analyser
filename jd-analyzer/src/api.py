
from fastapi import FastAPI
from pydantic import BaseModel
from analyzer import extract_skills_from_jd, compare_with_resume

app = FastAPI(title="JD Analyzer API")

class AnalyzeRequest(BaseModel):
    jd_text: str
    resume_skills: list[str] = []

@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    jd_skills = extract_skills_from_jd(req.jd_text)
    result = compare_with_resume(jd_skills, req.resume_skills)
    return {"jd_skills": jd_skills, **result}
