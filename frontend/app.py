
import streamlit as st
import requests


# --------------------------------
# Page Configuration
# --------------------------------

st.set_page_config(
    page_title="AI Career Copilot",
    page_icon="🚀",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# --------------------------------
# Session State
# --------------------------------

if "token" not in st.session_state:
    st.session_state.token = None

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "resume_id" not in st.session_state:
    st.session_state.resume_id = None


# --------------------------------
# Helper Function
# --------------------------------

def get_headers():
    return {
        "Authorization": f"Bearer {st.session_state.token}"
    }


# --------------------------------
# Application Title
# --------------------------------

st.title("🚀 AI Career Copilot")
st.caption("Your AI-powered Resume Analyzer and Career Assistant")

st.divider()


# --------------------------------
# Login and Registration
# --------------------------------

if not st.session_state.token:

    login_tab, register_tab = st.tabs(
        ["Login", "Register"]
    )

    with login_tab:

        st.subheader("Welcome Back!")

        email = st.text_input(
            "Email Address",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            try:
                response = requests.post(
                    f"{API_URL}/auth/login",
                    json={
                        "email": email,
                        "password": password
                    },
                    timeout=30
                )

                if response.status_code == 200:

                    data = response.json()

                    st.session_state.token = data["access_token"]

                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error(response.json().get("detail", "Login failed"))

            except requests.exceptions.RequestException:
                st.error("Cannot connect to the backend. Start FastAPI first.")

    with register_tab:

        st.subheader("Create Your Account")

        reg_email = st.text_input(
            "Email Address",
            key="register_email"
        )

        reg_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        if st.button("Register", use_container_width=True):

            try:
                response = requests.post(
                    f"{API_URL}/auth/register",
                    json={
                        "email": reg_email,
                        "password": reg_password
                    },
                    timeout=30
                )

                if response.status_code == 200:
                    st.success(
                        "Registration successful! "
                        "You can now log in. Check your email if confirmation is required."
                    )
                else:
                    st.error(response.json().get("detail", "Registration failed"))

            except requests.exceptions.RequestException:
                st.error("Cannot connect to the backend.")

# --------------------------------
# Main Dashboard
# --------------------------------

else:

    st.sidebar.title("👤 Dashboard")

    st.sidebar.success("You are logged in")

    if st.sidebar.button("Logout", use_container_width=True):

        st.session_state.token = None
        st.session_state.resume_text = ""
        st.session_state.resume_id = None

        st.rerun()

    st.header("Your Career Dashboard")

    st.write(
        "Upload your resume, analyze your skills, "
        "find suitable jobs, and prepare for interviews."
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📄 Resume Analysis",
            "✨ Resume Suggestions",
            "💼 Job Matching",
            "🎯 Interview Preparation"
        ]
    )

    # --------------------------------
    # Resume Upload and Analysis
    # --------------------------------

    with tab1:

        st.subheader("Upload Your Resume")

        uploaded_file = st.file_uploader(
            "Choose your resume PDF",
            type=["pdf"]
        )

        if st.button("Upload Resume"):

            if uploaded_file is None:

                st.warning("Please select a PDF file.")

            else:

                try:
                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    }

                    response = requests.post(
                        f"{API_URL}/resume/upload",
                        headers=get_headers(),
                        files=files,
                        timeout=60
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.session_state.resume_text = data["extracted_text"]
                        st.session_state.resume_id = data["resume_id"]

                        st.success("Resume uploaded successfully!")

                    else:
                        st.error(response.json().get("detail", "Upload failed"))

                except requests.exceptions.RequestException:
                    st.error("Unable to connect to the backend.")

        if st.session_state.resume_text:

            st.success("Resume is ready for analysis.")

            with st.expander("View Extracted Resume Text"):
                st.text(st.session_state.resume_text)

            if st.button("Analyze My Resume"):

                with st.spinner("Gemini AI is analyzing your resume..."):

                    try:
                        response = requests.post(
                            f"{API_URL}/resume/analyze",
                            headers=get_headers(),
                            json={
                                "resume_text": st.session_state.resume_text
                            },
                            timeout=120
                        )

                        if response.status_code == 200:

                            result = response.json()

                            st.subheader("AI Resume Analysis")

                            st.markdown(result["analysis"])

                        else:
                            st.error(response.json().get("detail", "Analysis failed"))

                    except requests.exceptions.RequestException:
                        st.error("Unable to connect to the backend.")

    # --------------------------------
    # Resume Suggestions
    # --------------------------------

    with tab2:

        st.subheader("Improve Your Resume")

        if not st.session_state.resume_text:

            st.info("Please upload your resume in the Resume Analysis tab first.")

        else:

            if st.button("Generate Resume Suggestions"):

                with st.spinner("Generating suggestions..."):

                    try:
                        response = requests.post(
                            f"{API_URL}/resume/suggestions",
                            headers=get_headers(),
                            json={
                                "resume_text": st.session_state.resume_text
                            },
                            timeout=120
                        )

                        if response.status_code == 200:

                            result = response.json()

                            st.subheader("Resume Improvement Suggestions")

                            st.markdown(result["suggestions"])

                        else:
                            st.error(response.json().get("detail", "Request failed"))

                    except requests.exceptions.RequestException:
                        st.error("Unable to connect to the backend.")

    # --------------------------------
    # Job Matching
    # --------------------------------

    with tab3:

        st.subheader("Find Your Job Match")

        job_description = st.text_area(
            "Paste the Job Description",
            height=250,
            placeholder="Paste the complete job description here..."
        )

        if st.button("Check Job Match"):

            if not st.session_state.resume_text:

                st.warning("Please upload your resume first.")

            elif not job_description.strip():

                st.warning("Please enter a job description.")

            else:

                with st.spinner("Analyzing job compatibility..."):

                    try:
                        response = requests.post(
                            f"{API_URL}/jobs/match",
                            headers=get_headers(),
                            json={
                                "resume_text": st.session_state.resume_text,
                                "job_description": job_description
                            },
                            timeout=120
                        )

                        if response.status_code == 200:

                            result = response.json()

                            score = result["match_score"]

                            st.subheader("Your Job Match Score")

                            st.metric(
                                label="Match Percentage",
                                value=f"{score}%"
                            )

                            st.progress(
                                max(0.0, min(float(score) / 100, 1.0))
                            )

                            st.subheader("Matched Skills")

                            st.write(
                                ", ".join(result["matched_skills"])
                                if result["matched_skills"]
                                else "No matching skills found."
                            )

                            st.subheader("Missing Skills")

                            st.write(
                                ", ".join(result["missing_skills"])
                                if result["missing_skills"]
                                else "No missing skills identified."
                            )

                            st.subheader("AI Job Match Explanation")

                            st.markdown(result["explanation"])

                        else:
                            st.error(response.json().get("detail", "Job matching failed"))

                    except requests.exceptions.RequestException:
                        st.error("Unable to connect to the backend.")


    # --------------------------------
    # Interview Preparation
    # --------------------------------

    with tab4:

        st.subheader("🎯 AI Interview Preparation")

        st.write(
            "Generate technical, coding, and HR interview questions "
            "using Google Gemini AI."
        )

        job_role = st.text_input(
            "Enter Your Target Job Role",
            placeholder="Example: Python Developer",
            key="interview_job_role"
        )

        skills = st.text_area(
            "Enter Your Technical Skills",
            placeholder="Example: Python, SQL, FastAPI, Machine Learning",
            height=120,
            key="interview_skills"
        )

        if st.button("Generate Interview Questions"):

            if not job_role.strip():

                st.warning("Please enter your target job role.")

            elif not skills.strip():

                st.warning("Please enter your technical skills.")

            else:

                with st.spinner(
                    "Gemini is generating interview questions..."
                ):

                    try:

                        response = requests.post(
                            f"{API_URL}/interview/generate",
                            headers=get_headers(),
                            json={
                                "skills": skills,
                                "job_role": job_role
                            },
                            timeout=120
                        )

                        if response.status_code == 200:

                            result = response.json()

                            st.success(
                                "Interview questions generated successfully!"
                            )

                            st.subheader("Your Interview Questions")

                            st.markdown(result["questions"])

                        else:

                            try:
                                error = response.json().get(
                                    "detail",
                                    "Interview generation failed."
                                )

                            except ValueError:
                                error = response.text

                            st.error(error)

                    except requests.exceptions.RequestException as e:

                        st.error(
                            f"Unable to connect to FastAPI: {e}"
                        )
