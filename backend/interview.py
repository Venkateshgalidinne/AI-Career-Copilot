
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from backend.auth import get_current_user
from backend.ai_service import generate_interview_questions


router = APIRouter(
    prefix="/interview",
    tags=["Interview Preparation"]
)


class InterviewRequest(BaseModel):
    skills: str = Field(min_length=1)
    job_role: str = Field(min_length=1)


@router.post("/generate")
def generate_questions(
    data: InterviewRequest,
    current_user=Depends(get_current_user)
):
    try:
        result = generate_interview_questions(
            data.skills,
            data.job_role
        )

        return {
            "message": "Interview questions generated successfully",
            "job_role": data.job_role,
            "questions": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Interview generation failed: {str(e)}"
        )
