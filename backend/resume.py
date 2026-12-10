
from io import BytesIO

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)

from pydantic import BaseModel, Field
from pypdf import PdfReader

from backend.database import supabase
from backend.auth import get_current_user

from backend.ai_service import (
    analyze_resume,
    generate_resume_suggestions
)


router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)


# Request model for resume analysis
class ResumeTextRequest(BaseModel):
    resume_text: str = Field(min_length=1)


# Upload PDF Resume
@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)
):

    # Check PDF extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Read uploaded file
    file_content = await file.read()

    # Check file size (5 MB)
    if len(file_content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size must be below 5 MB"
        )

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    try:

        # Extract text from PDF
        pdf = PdfReader(BytesIO(file_content))

        if pdf.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported"
            )

        resume_text = ""

        for page in pdf.pages:
            resume_text += page.extract_text() or ""

        if not resume_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF"
            )

        # Store resume in Supabase
        response = supabase.table("resumes").insert({
            "user_id": current_user.id,
            "file_name": file.filename,
            "extracted_text": resume_text
        }).execute()

        if not response.data:
            raise HTTPException(
                status_code=500,
                detail="Resume could not be saved"
            )

        return {
            "message": "Resume uploaded successfully",
            "resume_id": response.data[0]["id"],
            "file_name": file.filename,
            "extracted_text": resume_text
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Resume upload failed: {str(e)}"
        )


# Analyze Resume using Gemini AI
@router.post("/analyze")
def analyze_uploaded_resume(
    data: ResumeTextRequest,
    current_user=Depends(get_current_user)
):

    try:

        result = analyze_resume(data.resume_text)

        return {
            "message": "Resume analysis completed",
            "analysis": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Resume analysis failed: {str(e)}"
        )


# Generate Resume Improvement Suggestions
@router.post("/suggestions")
def resume_suggestions(
    data: ResumeTextRequest,
    current_user=Depends(get_current_user)
):

    try:

        result = generate_resume_suggestions(
            data.resume_text
        )

        return {
            "message": "Resume suggestions generated successfully",
            "suggestions": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Suggestion generation failed: {str(e)}"
        )
