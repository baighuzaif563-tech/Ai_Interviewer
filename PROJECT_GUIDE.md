# AI Interviewer: Simple Project Guide

This guide explains what each project file does in everyday language. You do not need to know how to code to use it.

## What the app does

AI Interviewer is a practice tool for technical job interviews. You can create an account, upload a PDF resume, choose a job role, answer interview questions, and review a score and feedback. Visitors can also try a live text demo without creating an account.

## Project files

### Main app and data

- **`app.py`** — The part you see and click: the live demo, login, resume upload, interview screens, history, and profile.
- **`database.py`** — Keeps track of accounts, resumes, interviews, answers, and reports in local SQLite or hosted PostgreSQL.

### `services` folder

These files handle work behind the screens:

- **`services/__init__.py`** — Marks `services` as a group of related Python files. It does not contain app features.
- **`services/auth_service.py`** — Creates accounts, checks logins, and safely stores password checks instead of plain-text passwords.
- **`services/resume_service.py`** — Checks uploaded PDFs, reads their text, sends it for analysis, and handles resume deletion.
- **`services/resume_storage.py`** — Saves resume PDFs locally during development or in a private Supabase Storage bucket when deployed.
- **`services/llm_service.py`** — Connects to Groq, the AI provider, to analyze resumes, create questions, evaluate answers, and summarize reports.
- **`services/interview_service.py`** — Runs the interview: chooses questions, keeps track of previous answers, and adapts question difficulty.
- **`services/report_service.py`** — Collects the interview evaluations and creates the final report.
- **`services/video_service.py`** — Connects to Beyond Presence to create the AI interviewer avatar, show its video call, and retrieve the finished transcript.

### Setup and instructions

- **`.env`** — Your private settings, such as API keys. Do not share it, upload it, or send it in a message.
- **`.env.example`** — A safe example showing the names of settings the app can use. It contains blank placeholders, not your personal keys.
- **`.gitignore`** — Tells Git not to include private settings and local data when saving project changes.
- **`requirements.txt`** — A list of extra Python components needed to run the app. You normally install them together rather than opening this file.
- **`README.md`** — Short setup and run instructions for someone installing the app.
- **`PROJECT_GUIDE.md`** — This plain-language explanation of the project files.

### `tests` folder

- **`tests/test_database_auth.py`** — Automatic checks for account login, password handling, and making sure one user cannot use another user's resume. These checks passed during the project setup.

## Files and folders created while the app runs

- **`data/`** — The app creates this folder to keep its local database and uploaded PDF resumes. It is not included in Git. Keep a backup if you need to preserve local records.
- **`data/ai_interviewer.db`** — The default local database file, created when the app first runs.
- **`data/resumes/`** — The folder where uploaded resume PDFs are kept.

## What is connected and what is not

- **Groq AI:** The app is set up to use Groq for resume analysis, interview questions, answer feedback, and reports. The no-login text demo also uses Groq with a fictional sample resume. Answers are sent only after the visitor agrees and are kept in temporary app-session memory, not saved as interview records.
- **Beyond Presence video:** The app creates and displays a Beyond Presence interviewer and retrieves the transcript after the call ends. The first question comes from Groq; Beyond Presence's managed AI asks follow-up questions; Groq evaluates the transcript and prepares the report. The app does not send its Groq API key to Beyond Presence.
- **Online hosting:** Production mode requires PostgreSQL and Supabase Storage so accounts, interview history, and PDF resumes survive app restarts. Configure their private connection settings in Streamlit Secrets; do not upload them to GitHub.

## Important privacy note

Your `.env` file may contain private credentials. Do not paste its contents into chat, screenshots, public websites, or GitHub. If a key is accidentally shared, replace or revoke it in the account that issued it.
