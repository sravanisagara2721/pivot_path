from typing import Literal

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from recommender import recommend as get_recommendation
from skills_extractor import read_text, extract_skills

from explainer import explain

app = FastAPI(title="PivotPath")


class UserData(BaseModel):
    skills: str = Field(min_length=1, max_length=2000)
    track: Literal["data_science","frontend", "backend", "fullstack", "testing","data_analyst","AI/ML_Engineer", "other"]
    goal: Literal["data_scientist", "ml_engineer", "frontend_dev", "backend_dev","data_analyst","AI/ML_Engineer","none"]
    urgency: Literal["quick", "particular"]
    experience: Literal["fresher", "internship", "1_2", "3_plus"]


@app.post("/recommend")
def recommend(data: UserData):
    result = get_recommendation(data)
    result["ai_explanation"] = explain(data, result)
    return result


@app.post("/extract-skills")
async def extract(file: UploadFile = File(...)):
    name = (file.filename or "").lower()
    if not name.endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF or TXT files are allowed.")

    content = await file.read()
    if len(content) > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File is too large (max 2 MB).")

    try:
        text = read_text(name, content)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this file.")

    return {"skills": extract_skills(text)}


# Must stay LAST: serves index.html at "/" and your CSS/JS files
app.mount("/", StaticFiles(directory="static", html=True), name="static")