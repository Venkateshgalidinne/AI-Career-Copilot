from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.interview import router as interview_router

from backend.auth import router as auth_router
from backend.resume import router as resume_router
from backend.job_matching import router as job_router

app = FastAPI(
    title="AI Career Copilot",
    description="AI-powered Resume Analysis and Job Matching System",
    version="1.0.0"
)

# Allow Streamlit frontend to connect

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Welcome API

@app.get("/")
def home():

    return {
        "message": "Welcome to AI Career Copilot API",
        "status": "Running successfully"
    }


# Health check

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# Register all routers

app.include_router(auth_router)
app.include_router(resume_router)
app.include_router(job_router)
app.include_router(interview_router)
