from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from backend.auth import get_current_user
from backend.ai_service import explain_job_match

router = APIRouter(prefix="/jobs", tags=["Job Matching"])


class JobMatchRequest(BaseModel):
    resume_text: str
    job_description: str


@router.post("/match")
def match_job(
    data: JobMatchRequest,
    current_user=Depends(get_current_user)
):

    try:
        skills_list = [
            "python",
            "sql",
            "machine learning",
            "deep learning",
            "fastapi",
            "streamlit",
            "pandas",
            "numpy",
            "tensorflow",
            "pytorch",
            "generative ai",
            "llm",
            "rag",
            "communication"
        ]

        resume = data.resume_text.lower()
        job = data.job_description.lower()

        required_skills = [
            skill for skill in skills_list
            if skill in job
        ]

        matched_skills = [
            skill for skill in required_skills
            if skill in resume
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in resume
        ]

        if required_skills:
            match_score = round(
                len(matched_skills) / len(required_skills) * 100,
                2
            )
        else:
            match_score = 0

        explanation = explain_job_match(
            data.resume_text,
            data.job_description
        )

        return {
            "match_score": match_score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "explanation": explanation
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )