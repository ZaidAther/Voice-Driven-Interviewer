import streamlit as st
from gemini_api import GeminiError, generate_next_question, transcribe_audio
from pdf_creator import create_pdf
import time

# --- Streamlit App Setup ---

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
            try:
                answer = transcribe_audio(audio_bytes)
            except GeminiError as exc:
                st.error(str(exc))
                answer = None
            if answer:
                st.session_state.history.append((st.session_state.current_question, answer))
                st.session_state.awaiting_answer = False
                st.rerun()

    # After answer is received, generate next question
    if not st.session_state.awaiting_answer and st.session_state.history:
        try:
            next_question = generate_next_question(
                st.session_state.history, interview_type, job_role, position, job_description
            )
        except GeminiError as exc:
            st.error(str(exc))
            st.stop()
        if "END_OF_INTERVIEW" in next_question:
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
