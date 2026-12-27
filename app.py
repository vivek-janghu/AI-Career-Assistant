import streamlit as st
import PyPDF2
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

client = None

if API_KEY:
    client = Groq(api_key=API_KEY)

# Page configuration
st.set_page_config(
    page_title="AI Career Assistant",
    page_icon="🚀",
    layout="wide"
)

# Skills
SKILLS = [
    "Python", "Java", "C++", "JavaScript",
    "HTML", "CSS", "SQL", "Machine Learning",
    "Deep Learning", "Artificial Intelligence",
    "Data Science", "React", "Django",
    "Flask", "Git", "GitHub", "Kotlin",
    "Android", "Communication",
    "Problem Solving", "Data Structures",
    "OOP", "DBMS"
]

# Groq AI function
def ask_groq(prompt):

    if not client:
        return "Groq API key not found. Check your .env file."

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.6,
            max_completion_tokens=3000
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Groq Error: {str(e)}"


# Extract PDF
def extract_pdf(file):

    try:
        reader = PyPDF2.PdfReader(file)

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    except Exception as e:
        return f"PDF Error: {str(e)}"


# Find skills
def find_skills(text):

    found = []

    for skill in SKILLS:
        if skill.lower() in text.lower():
            found.append(skill)

    return found


# Sidebar
st.sidebar.title("🚀 AI Career Assistant")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Resume Analyzer",
        "Job Matcher",
        "Mock Interview",
        "Career Roadmap"
    ]
)

st.title("🚀 AI Career Assistant")
st.caption("Your Personal AI Career Guide")


# Dashboard
if page == "Dashboard":

    st.header("Welcome to AI Career Assistant")

    st.write(
        "An AI-powered platform to improve your resume, "
        "match job descriptions, practice interviews "
        "and build your career roadmap."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Services", "4")
    col2.metric("AI Engine", "Groq")
    col3.metric("Version", "3.0")

    st.subheader("Our Features")

    st.write("📄 AI Resume Analyzer")
    st.write("🎯 Intelligent Job Matcher")
    st.write("🎤 AI Mock Interview")
    st.write("🗺️ Personalized Career Roadmap")

    if client:
        st.success("Groq AI Connected Successfully!")
    else:
        st.error("Groq API key not found. Check your .env file.")


# Resume Analyzer
elif page == "Resume Analyzer":

    st.header("📄 AI Resume Analyzer")

    uploaded_file = st.file_uploader(
        "Upload Your Resume (PDF)",
        type=["pdf"]
    )

    if uploaded_file:

        if st.button("Analyze Resume"):

            with st.spinner("AI is analyzing your resume..."):

                resume_text = extract_pdf(uploaded_file)

                if resume_text.strip():

                    skills = find_skills(resume_text)

                    st.session_state.resume_text = resume_text

                    st.subheader("Detected Skills")

                    st.write(
                        ", ".join(skills)
                        if skills else "No skills detected."
                    )

                    prompt = f"""
                    You are a professional resume reviewer.

                    Analyze this resume:

                    {resume_text}

                    Provide:

                    1. Resume summary
                    2. Technical skills
                    3. Strengths
                    4. Weaknesses
                    5. Missing skills
                    6. Improvement suggestions
                    7. Suitable job roles

                    Do not invent qualifications or experience.
                    """

                    result = ask_groq(prompt)

                    st.subheader("AI Resume Analysis")
                    st.write(result)

                else:
                    st.error("Could not extract PDF text.")


# Job Matcher
elif page == "Job Matcher":

    st.header("🎯 AI Job Matcher")

    job_description = st.text_area(
        "Paste Job Description",
        height=200
    )

    if st.button("Match My Resume With Job"):

        resume_text = st.session_state.get(
            "resume_text", ""
        )

        if not resume_text:
            st.warning("Please analyze your resume first.")

        elif not job_description.strip():
            st.warning("Please enter a job description.")

        else:

            with st.spinner("Comparing your resume with the job..."):

                prompt = f"""
                Compare this candidate resume with the job description.

                RESUME:
                {resume_text}

                JOB DESCRIPTION:
                {job_description}

                Provide:

                1. Overall compatibility assessment
                2. Matching skills
                3. Missing skills
                4. Candidate strengths
                5. Skills to learn
                6. Resume improvement suggestions
                7. Interview preparation advice

                Do not invent qualifications.
                Do not claim an exact ATS score.
                """

                result = ask_groq(prompt)

                st.subheader("AI Job Matching Report")
                st.write(result)


# Mock Interview
elif page == "Mock Interview":

    st.header("🎤 AI Mock Interview")

    role = st.selectbox(
        "Select Interview Role",
        [
            "Python Developer",
            "Java Developer",
            "Web Developer",
            "Android Developer",
            "Software Developer"
        ]
    )

    difficulty = st.selectbox(
        "Select Difficulty",
        [
            "Beginner",
            "Intermediate",
            "Advanced"
        ]
    )

    if st.button("Generate Interview Question"):

        prompt = f"""
        Act as a professional technical interviewer.

        Candidate Role: {role}
        Difficulty: {difficulty}

        Ask ONE important technical interview question.
        Do not provide the answer.
        """

        question = ask_groq(prompt)

        st.session_state.interview_question = question
        st.session_state.interview_role = role

    if "interview_question" in st.session_state:

        st.subheader("Interview Question")

        st.info(st.session_state.interview_question)

        answer = st.text_area(
            "Write Your Answer",
            height=150
        )

        if st.button("Evaluate My Answer"):

            if not answer.strip():

                st.warning("Please write your answer.")

            else:

                prompt = f"""
                Act as a professional technical interviewer.

                Role:
                {st.session_state.interview_role}

                Question:
                {st.session_state.interview_question}

                Candidate Answer:
                {answer}

                Evaluate the answer.

                Provide:

                1. Score out of 10
                2. Correct points
                3. Missing points
                4. Mistakes
                5. Improved answer
                6. Improvement tips

                Be fair and beginner-friendly.
                """

                with st.spinner("Evaluating your answer..."):

                    result = ask_groq(prompt)

                st.subheader("Interview Feedback")
                st.write(result)


# Career Roadmap
elif page == "Career Roadmap":

    st.header("🗺️ AI Career Roadmap")

    role = st.selectbox(
        "Choose Career Goal",
        [
            "Python Developer",
            "Java Developer",
            "Android Developer",
            "Web Developer",
            "Data Analyst",
            "Software Developer"
        ]
    )

    level = st.selectbox(
        "Current Level",
        [
            "Beginner",
            "Intermediate",
            "Advanced"
        ]
    )

    if st.button("Generate Career Roadmap"):

        prompt = f"""
        Act as an expert IT career mentor.

        Career Goal: {role}
        Current Level: {level}

        Create a detailed career roadmap.

        Include:

        1. Programming languages
        2. Technical skills
        3. Important tools
        4. Projects
        5. DSA preparation
        6. Git and GitHub
        7. Internship preparation
        8. Interview preparation
        9. Learning order

        Explain everything in simple language.
        """

        with st.spinner("Creating your roadmap..."):

            result = ask_groq(prompt)

        st.subheader("Your Personalized Career Roadmap")
        st.write(result)


# Footer
st.sidebar.markdown("---")
st.sidebar.caption("AI Career Assistant | Powered by Groq AI")