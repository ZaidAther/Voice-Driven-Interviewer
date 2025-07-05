import google.generativeai as genai

# --- Gemini API Setup ---
GENAI_API_KEY = "YOUR_GEMINI_API_KEY"  # Replace with your Gemini API key
genai.configure(api_key=GENAI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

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
        raise e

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
        raise e
