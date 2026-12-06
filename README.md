# 🎙️ Voice-Driven AI Interviewer

> Practice job interviews by talking to an AI. Gemini listens to your spoken answers, transcribes them, and adapts each next question to the role and what you just said.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Gemini](https://img.shields.io/badge/Google-Gemini-8E75B2)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)

## ✨ Features

- **Voice answers.** Record each answer in the browser. Gemini transcribes the audio directly, so there's no separate speech-to-text service.
- **Adaptive questioning.** Every question is generated from the job role, seniority, job description and the full transcript so far. The interview starts friendly and becomes more role-specific as it goes.
- **Interview types:** Technical, HR, Behavioral, or a custom type you name yourself.
- **Realistic session.** A 15-minute countdown, and a natural closing question ("Do you have any questions to ask?").
- **PDF transcript.** Download every question and answer as a PDF when the interview ends.

## 🧱 How it works

```mermaid
flowchart LR
    A[🎤 Recorded answer] --> B[Gemini: transcribe audio]
    B --> C[Transcript history]
    C --> D[Gemini: next question<br/>role + JD + history]
    D -->|question| E[Streamlit UI]
    D -->|END_OF_INTERVIEW| F[📄 PDF transcript]
    E --> A
```

## 🚀 Quick start

```bash
git clone https://github.com/ZaidAther/Voice-Driven-Interviewer.git
cd Voice-Driven-Interviewer
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Get a free Gemini API key at <https://aistudio.google.com/apikey> and set it as an environment variable:

```bash
# Windows (PowerShell)
$env:GEMINI_API_KEY="your-key"
# macOS / Linux
export GEMINI_API_KEY="your-key"
```

Run the app:

```bash
streamlit run app.py
```

In the sidebar, pick an interview type, enter the role, seniority and job description, then click **Start Interview**.

| Variable | Required | Default |
|---|---|---|
| `GEMINI_API_KEY` | yes | none |
| `GEMINI_MODEL` | no | `gemini-3.5-flash-lite` |

## 📁 Project structure

```
├── app.py           # Streamlit UI, interview state machine and timer
├── gemini_api.py    # Gemini calls: audio transcription and next-question generation
├── pdf_creator.py   # PDF transcript export (fpdf)
└── requirements.txt
```

## 🛠️ Tech stack

Python · Streamlit (`st.audio_input`) · Google Gemini (`google-genai` SDK) · fpdf

## 🗺️ Ideas for next steps

- Score each answer and generate end-of-interview feedback
- Read questions aloud with text-to-speech for a fully spoken interview
- Save sessions so candidates can track their progress
