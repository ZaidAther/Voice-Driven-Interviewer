"""Gemini calls for the voice interviewer: audio transcription and adaptive questions."""

import os

from google import genai
from google.genai import types

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
_client = None


class GeminiError(RuntimeError):
    """A Gemini call failed; the message is safe to show to the user."""


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise GeminiError("Set the GEMINI_API_KEY environment variable (free key: https://aistudio.google.com/apikey).")
        _client = genai.Client(api_key=api_key)
    return _client


def _generate(contents):
    try:
        response = _get_client().models.generate_content(model=MODEL, contents=contents)
    except GeminiError:
        raise
    except Exception as exc:
        if "429" in str(exc):
            raise GeminiError("Gemini API quota exceeded. Please wait a minute and try again.") from exc
        raise GeminiError(f"Gemini request failed: {exc}") from exc
    return (response.text or "").strip()


def transcribe_audio(audio_bytes, mime_type="audio/wav"):
    prompt = "Transcribe this interview answer in plain text."
    return _generate([prompt, types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)])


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
    return _generate(prompt)
