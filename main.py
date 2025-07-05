import streamlit as st
import google.generativeai as genai
from fpdf import FPDF
import tempfile
import os
import time

# --- Gemini API Setup ---
GENAI_API_KEY = "YOUR_GEMINI_API_KEY"  # <-- Replace with your Gemini API key
genai.configure(api_key=GENAI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# --- Helper Functions ---

def transcribe_audio(audio_bytes):
    audio_blob = {
        "mime_type": "audio/wav",
        "data": audio_bytes
    }
    prompt = "Transcribe this interview answer in plain text."
    try:
        response = model.generate_content([prompt, audio_blob])
        return response.text.strip()
    except Exception as e:
        if "429" in str(e):
            st.error("You have exceeded your Gemini API quota. Please wait a minute or check your billing.")
        else:
            st.error(f"Transcription error: {str(e)}")
        return None

def generate_next_question(history, interview_type, job_role, position, job_description):
    transcript = "\n".join([f"Q: {q}\nA: {a}" for q, a in history])
    prompt = (
        f"You are a professional interviewer conducting a {interview_type} interview for the position of {position} {job_role}.\n"
        f"Job Description: {job_description}\n"
        f"Here is the interview so far:\n{transcript}\n"
        "Start the interview with a friendly, open-ended, and commonly asked question for this role, such as asking about the candidate's background or motivation.\n"
        "As the interview progresses, analyze the candidate's answers and experience. Gradually introduce more technical or role-specific questions, but do not be too strict or technical at the start.\n"
        "Always keep questions relevant to the job description, job role, position, and the candidate's previous answers.\n"
        "Do not go off-topic. If all main topics are covered, reply only with END_OF_INTERVIEW. "
        "For the last question, ask: 'Do you have any questions to ask?'."
    )
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        if "429" in str(e):
            st.error("You have exceeded your Gemini API quota. Please wait a minute or check your billing.")
        else:
            st.error(f"Question generation error: {str(e)}")
        return None

def create_pdf(history):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for idx, (q, a) in enumerate(history, 1):
        pdf.multi_cell(0, 10, f"Q{idx}: {q}\nA{idx}: {a}\n")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmpfile:
        pdf.output(tmpfile.name)
        return tmpfile.name

# --- Streamlit App ---

st.title("AI Interviewer (Voice-Driven)")

# Session State Initialization
if "history" not in st.session_state:
    st.session_state.history = []
if "current_question" not in st.session_state:
    st.session_state.current_question = None
if "interview_started" not in st.session_state:
    st.session_state.interview_started = False
if "awaiting_answer" not in st.session_state:
    st.session_state.awaiting_answer = False
if "start_time" not in st.session_state:
    st.session_state.start_time = None
if "interview_ended" not in st.session_state:
    st.session_state.interview_ended = False

# Sidebar: Interview type, job role, position, and job description
interview_type = st.sidebar.selectbox(
    "Choose Interview Type",
    ["Technical", "HR", "Behavioral", "Custom"]
)
if interview_type == "Custom":
    custom_type = st.sidebar.text_input("Enter custom interview type")
    if custom_type:
        interview_type = custom_type

job_role = st.sidebar.text_input("Job Role (e.g., Data Scientist, Project Manager)", value="Software Engineer")
position = st.sidebar.text_input("Position (e.g., Senior, Junior, Lead)", value="Senior")
job_description = st.sidebar.text_area("Job Description (paste the JD here)", height=150)

# Start interview
if not st.session_state.interview_started:
    if st.button("Start Interview"):
        st.session_state.interview_started = True
        st.session_state.history = []
        st.session_state.current_question = f"Let's start your {interview_type} interview for the position of {position} {job_role}. Tell me about yourself."
        st.session_state.awaiting_answer = True
        st.session_state.start_time = time.time()  # Store start time
        st.session_state.interview_ended = False
        st.rerun()

# Timer and session end logic
if st.session_state.interview_started and st.session_state.start_time:
    elapsed_time = time.time() - st.session_state.start_time
    max_duration = 15 * 60  # 15 minutes in seconds
    time_left = max(0, int(max_duration - elapsed_time))
    mins, secs = divmod(time_left, 60)
    st.info(f"⏰ Time left: {mins:02d}:{secs:02d}")

    if elapsed_time > max_duration:
        st.session_state.interview_started = False
        st.session_state.current_question = None
        st.session_state.awaiting_answer = False
        st.session_state.interview_ended = True

# Main interview flow
if st.session_state.interview_started and not st.session_state.interview_ended:
    st.markdown(f"**Question:** {st.session_state.current_question}")

    if st.session_state.awaiting_answer:
        audio = st.audio_input("Record your answer (WAV format recommended)")
        if audio is not None:
            st.info("Transcribing your answer...")
            audio_bytes = audio.read()
            answer = transcribe_audio(audio_bytes)
            if answer:
                st.session_state.history.append((st.session_state.current_question, answer))
                st.session_state.awaiting_answer = False
                st.rerun()

    # After answer is received, generate next question
    if not st.session_state.awaiting_answer and st.session_state.history:
        next_question = generate_next_question(
            st.session_state.history, interview_type, job_role, position, job_description
        )
        if next_question == "END_OF_INTERVIEW":
            st.session_state.interview_started = False
            st.session_state.current_question = None
            st.session_state.interview_ended = True
        else:
            st.session_state.current_question = next_question
            st.session_state.awaiting_answer = True
        st.rerun()

# End interview and download PDF (if session ended for any reason)
if st.session_state.interview_ended and st.session_state.history:
    st.success("Interview complete! Download your transcript below.")
    pdf_path = create_pdf(st.session_state.history)
    with open(pdf_path, "rb") as f:
        st.download_button(
            label="Download Interview PDF",
            data=f,
            file_name="interview.pdf",
            mime="application/pdf"
        )
    # Reset state for next interview
    if st.button("Start New Interview"):
        st.session_state.history = []
        st.session_state.current_question = None
        st.session_state.awaiting_answer = False
        st.session_state.start_time = None
        st.session_state.interview_ended = False
        st.rerun()
