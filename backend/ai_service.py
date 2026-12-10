
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env")

# Create Groq client
client = Groq(api_key=GROQ_API_KEY)


def generate_ai_response(prompt):

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful AI career assistant. Give accurate answers in simple English."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.4,
        max_completion_tokens=3000
    )

    result = response.choices[0].message.content

    if not result:
        raise ValueError("Groq returned an empty response.")

    return result


def analyze_resume(resume_text):

    prompt = f"""
    Analyze the following resume:

    {resume_text}

    Provide:
    1. Professional Summary
    2. Technical Skills
    3. Education Details
    4. Strengths
    5. Missing Skills
    6. Resume Improvement Suggestions
    7. Suitable Job Roles

    Use simple English.
    Do not invent qualifications or experience.
    """

    return generate_ai_response(prompt)


def generate_interview_questions(skills, job_role):

    prompt = f"""
    Candidate Skills: {skills}
    Target Job Role: {job_role}

    Generate:
    1. Five technical interview questions.
    2. Three practical coding questions.
    3. Two HR interview questions.
    4. Suggested answers for every question.

    Keep answers beginner-friendly.
    """

    return generate_ai_response(prompt)


def generate_resume_suggestions(resume_text):

    prompt = f"""
    Review this resume:

    {resume_text}

    Suggest improvements for:
    1. Professional Summary
    2. Technical Skills
    3. Projects
    4. ATS Keywords
    5. Grammar and Formatting

    Do not create fake experience.
    """

    return generate_ai_response(prompt)


def explain_job_match(resume_text, job_description):

    prompt = f"""
    Compare this resume:

    {resume_text}

    With this job description:

    {job_description}

    Explain:
    1. Matching Skills
    2. Missing Skills
    3. Relevant Projects and Experience
    4. Recommendations to Improve the Match

    Do not invent candidate qualifications.
    """

    return generate_ai_response(prompt)
