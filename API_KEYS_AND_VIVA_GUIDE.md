# API Keys, Project Flow, and Viva Guide

This guide explains how the project's environment settings and AI services work
in simple terms. It describes the code, not the private values in your `.env`
file. Never add your actual API keys to this guide.

## 1. Simple explanation

Think of the app as a person using two different online services:

- **Groq** is the AI writing and analysis service. It reads resume text, creates
  interview questions, evaluates answers, and prepares reports.
- **Beyond Presence** provides the AI video interviewer for video interviews.
- An **API key** is like a private access card. The app presents it to the
  matching service to prove it is allowed to make a request.
- A **model name** tells Groq which AI model to use. It is not a secret key.
- The database stores accounts, resumes, interviews, answers, and reports.
  Local development uses SQLite; production can use Supabase PostgreSQL.

The Python app reads private settings on the computer/server. The keys should
not be shown in the page or sent to the browser.

## 2. Settings and what they do

The example file is [`.env.example`](./.env.example). It shows setting names
with blank placeholders; it does not contain your personal API keys.

| Setting | Meaning | Used by |
| --- | --- | --- |
| `GROQ_API_KEY` | Private credential that lets the app call Groq. | [`services/llm_service.py`](./services/llm_service.py) |
| `GROQ_MODEL` | The Groq model name. If blank, the app defaults to `openai/gpt-oss-120b`. This is not a secret. | [`services/llm_service.py`](./services/llm_service.py) |
| `BEYOND_PRESENCE_API_KEY` | Private credential for Beyond Presence video-interview API requests. | [`services/video_service.py`](./services/video_service.py) |
| `DATABASE_URL` | Selects the local SQLite file or hosted PostgreSQL database. Production requires PostgreSQL. | [`database.py`](./database.py) |
| `SUPABASE_URL` | URL of the Supabase project that stores uploaded resumes. | [`services/resume_storage.py`](./services/resume_storage.py) |
| `SUPABASE_SERVICE_ROLE_KEY` | Private server-side key used to write to the private resume bucket. Never expose it in the browser or commit it. | [`services/resume_storage.py`](./services/resume_storage.py) |
| `SUPABASE_STORAGE_BUCKET` | Private Supabase Storage bucket name. Defaults to `resumes`. | [`services/resume_storage.py`](./services/resume_storage.py) |
| `SECRET_KEY` | Loaded from settings, but currently not used by the app's code. Do not rely on it for login or password protection in this version. | [`app.py`](./app.py), [`services/auth_service.py`](./services/auth_service.py) |
| `APP_ENV` | Set to `production` on Streamlit Cloud to require persistent PostgreSQL instead of falling back to temporary local SQLite. | [`database.py`](./database.py) |

At startup, [`app.py`](./app.py) calls `load_dotenv()` to load settings from
`.env`. It can also read supported values from Streamlit secrets when they are
not already set in the environment.

For local development, `DATABASE_URL` can point to SQLite. For deployment,
configure a Supabase PostgreSQL connection string and the Supabase Storage
settings in Streamlit Secrets.

## 3. What happens in the app, step by step

### A. Starting the app

1. Run `python -m streamlit run app.py`.
2. [`app.py`](./app.py) loads configuration.
3. [`database.py`](./database.py) creates or opens the configured SQLite or
   PostgreSQL database and prepares its tables.
4. The app displays the landing page or the signed-in user's workspace.

### B. Registering and logging in

1. You enter your name, email, and password in the app.
2. [`services/auth_service.py`](./services/auth_service.py) checks the details.
3. It creates a random salt and a PBKDF2-SHA256 password hash. The database
   stores the hash, not the original readable password.
4. Login checks the entered password against the stored hash.
5. This login flow does not call Groq or Beyond Presence and does not use either
   API key.

### C. Uploading a resume

1. You choose a PDF on the Resume Management page.
2. [`services/resume_service.py`](./services/resume_service.py) checks that the
   file is a readable PDF and extracts its text.
3. It calls `analyze_resume()` in
   [`services/llm_service.py`](./services/llm_service.py).
4. The Groq service receives the extracted resume text and returns structured
   information such as skills, projects, experience, and education.
5. In local development, the app saves the PDF and extracted/parsed resume
   information under `data/` and in SQLite. In production, the PDF is saved to
   a private Supabase Storage bucket and its extracted/parsed information is
   saved in PostgreSQL.

**Privacy:** the extracted resume text is sent to Groq for analysis. Do not use
confidential information unless you are comfortable sending it to that service.

### D. Starting a text interview

1. You choose a saved resume and a target role.
2. [`services/interview_service.py`](./services/interview_service.py) loads the
   parsed resume information from the database.
3. It asks Groq for a personalized first question and saves the interview and
   question in the database.
4. The Current Interview page displays the saved question.

### E. Answering questions and getting feedback

1. You submit an answer in the Current Interview page.
2. The interview service sends the question, your answer, and job role to Groq
   for evaluation.
3. The app saves the answer and evaluation.
4. It uses interview history and the latest evaluation to request the next
   question. The current code selects Hard after a score of 8 or higher, Easy
   below 5, and Medium otherwise.
5. The Groq API key authenticates these calls; it is not part of the interview
   question or answer text.

### F. Completing a text interview

1. You choose to end the interview and generate a report.
2. [`services/report_service.py`](./services/report_service.py) gathers saved
   answers and evaluations.
3. Groq prepares a summary, strengths, weaknesses, recommendations, and final
   assessment.
4. The report and overall score are saved in the database and shown in
   Interview History.

### G. Starting and completing a video interview

1. When you select Video mode, the app asks Beyond Presence for available
   interviewer avatars.
2. The app asks Groq to create the first interview question.
3. [`services/video_service.py`](./services/video_service.py) sends a request to
   Beyond Presence to create the video interviewer. It provides the selected
   role, first question, avatar, and a parsed resume summary limited to 4,000
   characters.
4. The video interviewer is shown in the app. Beyond Presence conducts the
   conversation and handles the interview audio/video.
5. After you end the call, the app retrieves the completed conversation
   transcript from Beyond Presence.
6. The app pairs questions with answers, asks Groq to evaluate the answers, and
   saves the resulting interview report.

**Privacy:** video interview information and the conversation are handled by
Beyond Presence. The app later sends question-and-answer content to Groq for
evaluation. The Groq key is not sent to Beyond Presence, and the Beyond
Presence key is not sent to Groq.

### H. Trying the live demo without an account

1. Select **Try Demo** on the landing page. No email, password, account, or
   uploaded resume is needed.
2. The app uses a clearly labelled fictional sample resume and asks Groq for a
   real question for the selected role.
3. Before evaluating an answer, the visitor must confirm that it can be sent to
   Groq. The answer is also used in a Groq request if the visitor asks for an
   adaptive follow-up.
4. Demo answers and feedback stay in temporary Streamlit session memory. The
   demo does not create an account or an interview record in the database.
5. The demo is text-only. It does not create a Beyond Presence video session.
6. A session can generate up to three demo questions to help limit provider
   usage.

The demo still makes live Groq requests, which may count toward the configured
Groq account's usage. Visitors should not enter personal or confidential
information.

## 4. Which service receives which information?

- **Groq:** extracted resume text for resume analysis; job role, parsed resume
  details, and question history for question generation; answers for evaluation;
  and evaluation data for report generation. The guest demo sends its fictional
  sample profile, selected role, and any submitted answer used for feedback or a
  follow-up.
- **Beyond Presence:** video-interviewer setup details, a parsed resume summary,
  and the live video conversation. The app later retrieves the completed
  transcript.
- **SQLite database:** account records, password hashes, resumes, interview
  questions, answers, evaluations, and reports.
- **Browser:** shows the app and the video interviewer. The API keys are meant
  to remain in the Python app, not in browser code.

## 5. Common key and connection problems

| What you see | Simple meaning |
| --- | --- |
| Missing `GROQ_API_KEY` | The app cannot use its Groq AI features until the setting is supplied. |
| Groq HTTP 401 | Groq rejected the key; check that it is correct and active. |
| Groq HTTP 403 | The request, model, or account may not have permission. |
| Groq HTTP 429 | Too many requests in a short time; wait and retry. |
| Missing `BEYOND_PRESENCE_API_KEY` | Video-interview API features cannot run. |
| Beyond Presence HTTP 401 | Beyond Presence rejected its key. |
| Beyond Presence HTTP 402 or 429 | The account plan, usage, or concurrent-session limit may prevent the request. |
| Connection or timeout message | The app could not reach the provider; check the internet connection and try again. |

Never paste an API key into an error report or screenshot. If a key is exposed,
replace or revoke it in the provider's account.

## 6. Job interview or college viva questions

### 1. What is an API?

An API is a way for one program to request a service from another program.
This project uses APIs to ask Groq for AI work and Beyond Presence for video
interview features.

### 2. What is an API key?

It is a private credential that identifies and authorizes the app when it
connects to a service. It must be kept secret.

### 3. Why are API keys kept in `.env`?

It keeps private values outside the Python source code. The app loads them when
it starts, so developers do not need to write the actual key directly into the
program.

### 4. What is the difference between `GROQ_API_KEY` and `GROQ_MODEL`?

`GROQ_API_KEY` proves the app can use Groq. `GROQ_MODEL` tells Groq which model
to use. The model name is not a password.

### 5. Why does the project use two AI services?

Groq handles text-based AI tasks such as questions and evaluations.
Beyond Presence provides the video interviewer experience.

### 6. Does the login page use the Groq API key?

No. Login checks the local database. Groq is used for resume analysis and
interview AI features.

### 7. Does the app send the Groq key to Beyond Presence?

No. Each key is used only for requests to its own provider.

### 8. What information is sent to Groq?

Resume text is sent for analysis. Interview questions, answers, and relevant
resume or evaluation details are sent for generating questions, feedback, and
reports.

### 9. What information is sent to Beyond Presence?

Video interview setup information and a parsed resume summary are used to set
up the interviewer. Beyond Presence handles the video conversation, and the app
retrieves its transcript afterwards.

### 10. What does `DATABASE_URL` do?

It tells the app which SQLite file or PostgreSQL database to use for account
and interview data. It is not an API key. Production requires PostgreSQL so
records are not lost when the hosted app restarts.

### 11. How are user passwords stored?

The app stores a salted PBKDF2-SHA256 hash instead of saving the original
password as readable text.

### 12. Is `SECRET_KEY` used for login in this version?

No. It is loaded from settings but the current project code does not use it.
Login uses password hashing in `services/auth_service.py`.

### 13. What happens if an API key is wrong?

The provider rejects the request. The app shows an error message rather than
receiving a normal AI answer.

### 14. How can API keys be protected?

Keep them in private settings, do not commit or share `.env`, do not include
keys in screenshots, and replace a key if it is exposed.

### 15. Can someone try the app without creating an account?

Yes. The landing page has a live text demo that uses a fictional sample resume
and Groq. The visitor does not need to enter an email or password.

### 16. Does the demo save a visitor's answer?

No interview or account record is saved. The answer stays in temporary app
session memory so the visitor can see feedback and try an adaptive follow-up.

### 17. How many questions can a visitor try in the demo?

The demo allows up to three generated questions in one app session. This helps
limit Groq usage.

## 7. Important security reminders

- The project’s [`.gitignore`](./.gitignore) excludes `.env`, Streamlit secrets,
  and local `data/` files from Git.
- `.gitignore` helps prevent accidental commits, but it does not protect a key
  if you copy it into chat, email, or a public website.
- Do not share the actual contents of `.env`.
- `SECRET_KEY` is currently unused; do not assume it is securing sessions or
  passwords in this version.
- Streamlit Cloud production mode uses PostgreSQL and a private Supabase
  Storage bucket. Keep the Supabase connection string and service-role key in
  Streamlit Secrets only.
