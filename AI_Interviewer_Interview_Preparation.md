# AI Interviewer Project --- Complete Interview Preparation Notes

> Simple-language notes for explaining the project in a technical
> interview.
>
> **Important:** The notes below describe the project design in the PRD.
> Only say that a feature is implemented if it is actually present in
> your code. If something is planned, say: "This is part of the planned
> design / next version."

------------------------------------------------------------------------

## 1. Project in one minute

**Project name:** AI Interviewer

**What is it?**

AI Interviewer is an AI-based mock interview platform. A user uploads a
resume, chooses a job role and difficulty level, and then takes a text
or video interview. The AI asks questions based on the user's resume and
selected role. It checks the user's answers and prepares a report
showing scores, strengths, weaknesses and suggestions for improvement.

**Problem it solves**

Normal mock interviews may not give every candidate personalised
questions or quick, detailed feedback. This project aims to make
interview practice more personal by using the candidate's resume and
selected job role.

### 60-second interview answer

"My project is an AI-powered mock interview platform. First, the user
logs in and uploads a PDF resume. The application extracts details such
as skills, projects, education and experience. The user then selects a
job role, difficulty level and interview mode. We send the relevant
resume details and interview settings to Groq's LLM to generate
questions. After every answer, the AI evaluates the response and uses
the previous answer and interview context to generate the next question.
The platform can also support a video interview experience through
Beyond Presence. At the end, the user gets a report containing scores,
strengths, weaknesses and improvement suggestions. Interview history can
also be stored for later access."

### One-line architecture

`Streamlit UI → Python application logic → Groq LLM / Beyond Presence API → Answer evaluation → Database → Final report`

------------------------------------------------------------------------

## 2. Complete project flow

1.  **User authentication:** The user registers or logs in and opens the
    dashboard.
2.  **Resume upload:** The user uploads a PDF resume.
3.  **Resume parsing:** Python extracts text from the PDF and identifies
    useful details such as skills, projects, education and experience.
4.  **Interview setup:** The user selects the job role, difficulty level
    and text or video mode.
5.  **Question generation:** Resume details and interview settings are
    sent to Groq's LLM. The LLM generates relevant questions.
6.  **Adaptive interview:** The user answers a question. The AI
    evaluates the answer, and the previous answer/evaluation helps
    decide the next question.
7.  **Video interview (optional):** Beyond Presence is integrated to
    support the AI video interviewer experience.
8.  **Answer evaluation:** The AI checks the answer using criteria such
    as relevance, correctness, clarity and completeness.
9.  **Final report:** The user receives scores, strengths, weaknesses
    and suggestions.
10. **Interview history:** Interview sessions and reports can be saved
    and viewed later.

### Remember the responsibility of each technology

  -----------------------------------------------------------------------
  Technology / part                   Simple responsibility
  ----------------------------------- -----------------------------------
  Streamlit                           Builds the user interface:
                                      dashboard, forms and interview
                                      screens

  Python                              Handles application logic, resume
                                      processing and interview workflow

  Groq API                            Provides fast access to an LLM for
                                      generating questions and evaluating
                                      answers

  Beyond Presence                     Supports the video-interviewer
                                      experience

  Database                            Stores users, interview sessions,
                                      answers and reports

  PDF-processing library              Extracts text from an uploaded PDF
                                      resume
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 3. Main challenges and how to explain them

These are engineering challenges identified from the project design. Do
not claim that you personally solved them unless you really implemented
the solution.

  -----------------------------------------------------------------------
  Challenge               What makes it           How to explain the
                          difficult?              approach
  ----------------------- ----------------------- -----------------------
  Resume parsing          A PDF contains          Extract the text and
                          unstructured text, and  process it to identify
                          useful details must be  skills, projects,
                          extracted from it.      education and
                                                  experience.

  AI hallucinations       An LLM may generate     Give it relevant resume
                          incorrect or unrelated  and job-role context,
                          information.            write clear prompts and
                                                  validate its output.

  Adaptive questions      The next question       Pass the previous
                          should depend on the    answer and its
                          candidate's previous    evaluation into the
                          answer.                 next
                                                  question-generation
                                                  step.

  Consistent evaluation   AI scores may vary or   Use a fixed evaluation
                          may not follow the same rubric and request
                          standard.               structured output.

  API failures            An external service may Handle exceptions and
                          be slow, unavailable or timeouts; retry
                          return an invalid       temporary failures a
                          response.               limited number of
                                                  times.

  Video integration       The video service must  Keep video interaction
                          work with the           and interview/question
                          application's interview logic as separate
                          flow.                   responsibilities.

  Session management      The app must remember   Maintain interview
                          which question the user state during the
                          is answering.           session and save
                                                  important information
                                                  in the database.

  Data persistence        The user may want to    Store interview
                          view old interviews     sessions, answers and
                          later.                  reports in the
                                                  database.

  Security                API keys and private    Protect secrets,
                          resumes must not be     validate uploads and
                          exposed.                restrict access to user
                                                  data.

  Deployment              The app needs correct   Configure the
                          dependencies, secrets   deployment environment
                          and persistent storage. and use reliable
                                                  database/file storage.
  -----------------------------------------------------------------------

**Strong interview statement:**

"One important engineering challenge is maintaining context across
multiple interview rounds. The next question should be based on the
candidate's earlier answers, while the evaluation should follow the same
scoring criteria throughout the interview."

------------------------------------------------------------------------

# 4. Top 30 interview questions with simple answers

Learn the idea and keywords. Do not memorise answers word for word.
Explain them naturally.

## A. Project understanding and architecture

### Q1. Tell me about your project.

**Answer:**

"My project is an AI-powered mock interview platform. A user uploads a
resume, selects a job role and difficulty level, and takes a text or
video interview. The AI generates personalised questions, evaluates the
answers and provides a final performance report."

**Keywords:** AI-powered, resume-based, adaptive interview, LLM,
personalisation, evaluation.

### Q2. What problem does your project solve?

**Answer:**

"Traditional interview practice may not provide personalised questions
and detailed feedback. My platform uses the candidate's resume and
selected job role to create relevant questions. It also gives feedback
so candidates can understand their weak areas and improve."

**Keywords:** Personalisation, automation, role-specific questions,
feedback.

### Q3. Explain your project's architecture.

**Answer:**

"The user interacts with the application through Streamlit. Python
handles the main application logic, resume processing and interview
flow. Groq is used for LLM-based question generation and answer
evaluation. Beyond Presence supports the video-interviewer experience.
The database stores user details, interview sessions, answers and
reports."

**Keywords:** Frontend, application logic, API integration, LLM
inference, database persistence.

### Q4. Why did you choose Python?

**Answer:**

"Python has many useful libraries for AI, PDF processing and API
integration. It is also easy to develop with, so it helps build AI
applications faster."

**Keywords:** AI ecosystem, libraries, rapid development, API
integration.

### Q5. Why Streamlit instead of React?

**Answer:**

"Streamlit lets us build an interactive application directly in Python.
It is useful for quickly building an AI-focused project without
initially maintaining a separate frontend and backend. React could be
considered later if the application needs a more advanced user
interface."

**Keywords:** Rapid prototyping, Python integration, simplicity,
trade-off.

### Q6. Why did you choose Groq?

**Answer:**

"Groq provides LLM inference through an API with a focus on fast
responses. Speed matters in an interview because the application may
need to generate questions and evaluate answers several times."

**Keywords:** LLM inference, low latency, API integration.

### Q7. What is an LLM?

**Answer:**

"LLM means Large Language Model. It is an AI model trained on a large
amount of text so that it can understand and generate human-like
language. In this project, it helps generate interview questions and
evaluate candidate answers."

**Keywords:** NLP, context, text generation, language model.

### Q8. What is the role of Beyond Presence?

**Answer:**

"Beyond Presence is integrated to support the AI video-interviewer
experience. It handles the video interaction layer, while our Python
application manages the interview workflow and Groq handles LLM-based
question generation and evaluation."

**Keywords:** Video interaction, API integration, separation of
responsibilities.

------------------------------------------------------------------------

## B. Resume processing and AI

### Q9. How do you process an uploaded resume?

**Answer:**

"First, the user uploads a PDF. Python uses a PDF-processing library to
extract the text. We then process that text to identify details such as
skills, projects, education and experience. These details are used as
context for generating personalised interview questions."

**Keywords:** PDF parsing, text extraction, data processing, resume
context.

### Q10. How do you generate personalised questions?

**Answer:**

"We provide the LLM with the candidate's extracted resume details,
selected job role and difficulty level. The model uses this information
to generate questions that are relevant to the candidate."

**Keywords:** Prompt engineering, context-aware generation,
personalisation.

### Q11. What is prompt engineering?

**Answer:**

"Prompt engineering means writing clear instructions and giving the
right context to an LLM so that it produces the output we need. Here,
the prompt can include the candidate's background, job role, difficulty
level and the format expected from the model."

**Keywords:** Context, instructions, structured output, output
constraints.

### Q12. How does adaptive questioning work?

**Answer:**

"After the candidate answers a question, the LLM evaluates the answer.
We pass the answer and its evaluation, along with the interview context,
into the next question-generation step. This helps the next question
depend on the candidate's previous performance."

**Keywords:** Context management, feedback loop, adaptive logic,
conversation history.

### Q13. How do you control question difficulty?

**Answer:**

"We include the selected difficulty level in the prompt used to generate
questions. The system can also use the candidate's previous performance
to adjust the difficulty of later questions."

**Keywords:** Difficulty levels, performance-based adaptation, prompt
parameters.

### Q14. What is the difference between an LLM and rule-based logic?

**Answer:**

"Rule-based logic follows conditions written by the developer, such as
if-else statements. An LLM can understand the given context and generate
flexible language-based responses. In our project, normal application
logic manages the workflow, while the LLM handles question generation
and answer evaluation."

**Keywords:** Rule-based system, context understanding, generative AI,
hybrid architecture.

### Q15. How do you reduce hallucinations?

**Answer:**

"An LLM can sometimes give incorrect or made-up information. We can
reduce this by giving it relevant resume and job-role details, writing
clear prompts and asking for structured responses. We should also
validate the output instead of trusting every response blindly."

**Keywords:** Grounding, prompt constraints, validation, hallucination
mitigation.

------------------------------------------------------------------------

## C. Evaluation and video functionality

### Q16. How does answer evaluation work?

**Answer:**

"We send the candidate's answer to the LLM along with the original
question and evaluation criteria. The model checks the answer for
relevance, correctness, clarity and completeness. It then returns a
score and feedback."

**Keywords:** Evaluation rubric, relevance, correctness, structured
feedback.

### Q17. How do you make AI scoring consistent?

**Answer:**

"We define a standard evaluation rubric and use the same criteria for
each answer. We also ask the model to return the evaluation in a
structured format and validate the score and feedback."

**Keywords:** Standardised rubric, consistency, validation, structured
response.

### Q18. What is the difference between text and video interviews?

**Answer:**

"In text mode, the candidate submits answers through a text interface.
In video mode, Beyond Presence supports the AI interviewer interaction.
Both modes follow the application's interview and evaluation workflow."

**Keywords:** Text interaction, video interaction, shared backend logic.

### Q19. How do you handle a failed API request?

**Answer:**

"We should handle API exceptions, timeouts and invalid responses. If the
problem is temporary, we can retry the request a limited number of times
using exponential backoff. If it still fails, we show a clear error
message instead of allowing the application to crash."

**Keywords:** Exception handling, timeout, retry, exponential backoff,
graceful failure.

### Q20. How do you maintain interview context?

**Answer:**

"We maintain the current interview state, including previous questions,
answers and evaluation results. Streamlit session state can keep
temporary information while the user is using the application. The
database stores information that must remain available later, such as
interview history and reports."

**Keywords:** Session state, context management, database persistence.

------------------------------------------------------------------------

## D. Database, security and deployment

### Q21. What information do you store in the database?

**Answer:**

"We need to store information about users, resumes, interview sessions,
questions, responses and reports. Keeping these records organised makes
it easier to retrieve previous interviews and their results."

**Keywords:** Relational database, data modelling, relationships,
persistence.

### Q22. Why keep interview questions and responses in separate tables?

**Answer:**

"One interview can contain many questions, and each question can have a
response. Keeping questions and responses separate reduces repeated data
and makes individual answers easier to retrieve, update and analyse."

**Keywords:** Normalisation, one-to-many relationship, data integrity.

### Q23. What is the difference between session state and database storage?

**Answer:**

"Session state keeps temporary information while the user is interacting
with the application. Database storage keeps information permanently, or
until it is deleted, so the user can access previous interviews and
reports later."

**Keywords:** Temporary state, persistence, session management.

### Q24. How do you secure API keys?

**Answer:**

"API keys should never be hardcoded in the source code. We can store
them in environment variables during local development and use Streamlit
Secrets during deployment. We should also make sure that keys are not
exposed in logs or frontend code."

**Keywords:** Environment variables, secrets management, credential
protection.

### Q25. How do you protect uploaded resumes?

**Answer:**

"We should check the uploaded file's type and size, restrict access to
the file and avoid exposing resume links publicly. We should also follow
suitable data-retention and deletion rules because resumes contain
personal information."

**Keywords:** File validation, access control, privacy, data protection.

### Q26. How would you deploy this project?

**Answer:**

"We can deploy the Streamlit application on a supported hosting
platform, such as Streamlit Community Cloud. We need to configure
dependencies, secrets and database connectivity. For production, we
should also use reliable external storage for files and a persistent
database."

**Keywords:** Deployment, cloud hosting, secrets, persistent storage,
configuration.

### Q27. How would you scale this application?

**Answer:**

"I would keep the application divided into clear modules, improve
database queries and use caching where it makes sense. Long-running work
could be moved to background workers. I would also monitor API response
times and add rate limiting to control excessive requests."

**Keywords:** Modular architecture, caching, background processing, rate
limiting, monitoring.

------------------------------------------------------------------------

## E. Advanced and scenario-based questions

### Q28. What happens if Groq becomes unavailable?

**Answer:**

"The application should catch the API error and preserve the candidate's
current interview progress. It should show a retry option instead of
losing the user's work. In a future version, we could also integrate
another LLM provider as a fallback."

**Keywords:** Fault tolerance, graceful failure, retry, fallback
provider.

### Q29. What would you improve in the next version?

**Answer:**

"I would improve evaluation accuracy, add more detailed performance
analytics and improve interview history. I would also support more
document formats, improve scalability and add more automated tests."

**Keywords:** Roadmap, analytics, accuracy, scalability, testing.

### Q30. What was your biggest learning from this project?

**Answer:**

"This project taught me how to use an LLM as part of a complete
application, instead of only making a basic AI API call. I learned about
prompt engineering, API integration, session management, database
storage, error handling and connecting different services into one
workflow."

**Keywords:** End-to-end development, system integration, problem
solving, AI engineering.

------------------------------------------------------------------------

# 5. Important technical keywords --- simple meanings

  -----------------------------------------------------------------------
  Keyword                             Simple meaning
  ----------------------------------- -----------------------------------
  LLM                                 An AI model that understands and
                                      generates text

  Prompt engineering                  Writing clear instructions for an
                                      AI model

  Inference                           The process of getting an output
                                      from a trained AI model

  Context                             Information given to the AI so it
                                      can answer correctly

  API integration                     Connecting your application to
                                      another service

  Modular architecture                Dividing an application into
                                      smaller, organised parts

  Persistence                         Saving data so it is available
                                      later

  Normalisation                       Organising database tables to
                                      reduce repeated data

  Relationship                        A connection between database
                                      records or tables

  Latency                             The time taken to receive a
                                      response

  Caching                             Keeping frequently used data
                                      temporarily to avoid repeated work

  Authentication                      Checking who the user is

  Authorisation                       Checking what the user is allowed
                                      to access

  Secrets management                  Storing API keys and passwords
                                      safely

  Timeout                             Stopping a request if it takes too
                                      long

  Retry                               Trying a failed request again

  Exponential backoff                 Increasing the waiting time between
                                      retries

  Fault tolerance                     Designing the app to handle
                                      failures safely

  Graceful degradation                Keeping useful parts working when
                                      one service fails

  Evaluation rubric                   A fixed set of criteria used to
                                      score answers

  Structured output                   An output that follows a defined
                                      format

  Hallucination                       When an AI gives information that
                                      sounds correct but is wrong or made
                                      up

  Rate limiting                       Restricting how many requests can
                                      be made in a period

  Background worker                   A separate process that handles
                                      work without blocking the user
                                      interface

  Monitoring                          Checking an application's health,
                                      errors and performance
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 6. Short revision sheet

Before the interview, remember these points:

-   **Project:** AI-powered mock interview platform.
-   **User flow:** Login → Resume upload → Resume parsing → Interview
    setup → Question generation → Answer → Evaluation → Next question →
    Report → History.
-   **UI:** Streamlit.
-   **Application logic:** Python.
-   **LLM service:** Groq.
-   **Video integration:** Beyond Presence.
-   **Input document:** PDF resume.
-   **Personalisation context:** Resume details + job role + difficulty.
-   **Adaptive flow:** Previous answer and evaluation help generate the
    next question.
-   **Evaluation criteria:** Relevance, correctness, clarity and
    completeness.
-   **Temporary state:** Streamlit session state.
-   **Long-term storage:** Database.
-   **Security:** File validation, access control and protected API
    keys.
-   **Reliability:** Exceptions, timeouts, limited retries and clear
    error messages.

## A safe way to talk about features

Be clear about the difference between what exists and what you would
add:

-   If it is implemented and tested: "I implemented..."
-   If it is designed but not yet implemented: "The design supports..."
    or "I planned to..."
-   If it is a future improvement: "In the next version, I would..."

For example, do not say "I implemented exponential backoff" unless you
can show the code. If it is only a proposed solution, say "I would use
limited retries with exponential backoff."

------------------------------------------------------------------------

# 7. Real interviewer mock round

Now practise as if you are sitting in a technical interview.

**How this mock interview works:**

1.  I ask one question at a time.
2.  You answer as if you are speaking to an interviewer.
3.  Your answer is evaluated strictly out of 10.
4.  You receive feedback about incorrect points and missing technical
    keywords.
5.  You receive an improved, interview-ready answer.
6.  Then we move to the next question.

### Round 1 --- Project understanding

**Question 1 of 30**

**Interviewer:**

"Tell me about your AI Interviewer project. Explain its complete
workflow, the technologies you used, and what makes it different from a
traditional mock interview platform?"

Try answering in about 60--90 seconds. Focus on the problem, workflow,
technology choices and the adaptive interview feature.

------------------------------------------------------------------------

## Final interview advice

Your goal is not to use the maximum number of technical keywords. Your
goal is to explain clearly:

1.  What problem the project solves.
2.  How the complete workflow operates.
3.  What each technology does and why it was selected.
4.  How the AI uses resume context and previous answers.
5.  How answers are evaluated.
6.  How data is stored and protected.
7.  What happens when an external API fails.
8.  What you personally implemented and what is still planned.

**Most important:** An interviewer may ask you to show the code or
explain the actual API and database flow. Be honest about your
implementation. A clear and truthful explanation is stronger than
claiming features you cannot demonstrate.
