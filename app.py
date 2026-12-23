import html
import json
import os

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

import database
from app_theme import (
    APP_PAGES,
    render_app_navigation,
    render_app_styles,
    render_page_heading,
)
from landing_page import render_landing_page
from services import (
    auth_service,
    interview_service,
    report_service,
    resume_service,
    resume_storage,
    video_service,
)
from services.llm_service import LLMServiceError, evaluate_answer, generate_question


ROLES = [
    "Software Engineer",
    "Backend Developer",
    "Frontend Developer",
    "AI/ML Engineer",
    "DevOps Engineer",
    "Data Engineer",
]

DEMO_RESUME_DATA = {
    "skills": ["Python", "REST APIs", "PostgreSQL", "Git"],
    "projects": [
        {
            "name": "TaskFlow API (sample project)",
            "technologies": ["Python", "FastAPI", "PostgreSQL"],
            "description": (
                "A fictional task-management API used only to demonstrate "
                "resume-based interview questions."
            ),
        }
    ],
    "experience": [
        {
            "role": "Junior Backend Developer (sample experience)",
            "description": "Built and tested API endpoints for a sample project.",
        }
    ],
    "education": ["Computer Science (sample profile)"],
    "languages": ["Python"],
    "frameworks": ["FastAPI"],
    "tools": ["Git"],
}
DEMO_MAX_QUESTIONS = 3


def navigate_to(page):
    st.session_state["page"] = page
    st.rerun()


def load_configuration():
    load_dotenv()
    try:
        secrets = st.secrets.to_dict()
    except StreamlitSecretNotFoundError:
        secrets = {}
    for key in (
        "APP_ENV", "DATABASE_URL", "GROQ_API_KEY", "GROQ_MODEL",
        "BEYOND_PRESENCE_API_KEY", "SECRET_KEY", "SUPABASE_URL",
        "SUPABASE_SERVICE_ROLE_KEY", "SUPABASE_STORAGE_BUCKET",
    ):
        if key not in os.environ and key in secrets:
            os.environ[key] = str(secrets[key])


@st.cache_resource
def initialize_database(database_url):
    database.validate_configuration()
    resume_storage.validate_configuration()
    database.init_db()


def show_authentication():
    render_landing_page()
    show_live_demo()
    st.markdown('<div id="auth"></div>', unsafe_allow_html=True)
    st.subheader("Start practicing")
    st.caption("Log in to continue or create an account to begin your first interview.")
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            user = auth_service.login_user(email, password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            st.error("Email or password is incorrect.")
    with register_tab:
        with st.form("register_form"):
            name = st.text_input("Name")
            email = st.text_input("Email", key="register_email")
            password = st.text_input("Password (at least 8 characters)", type="password",
                                     key="register_password")
            submitted = st.form_submit_button("Create account", type="primary")
        if submitted:
            try:
                user = auth_service.register_user(name, email, password)
                st.session_state["user"] = {
                    "id": user["id"], "name": user["name"], "email": user["email"]
                }
                st.rerun()
            except ValueError as error:
                st.error(str(error))


def show_live_demo():
    st.session_state.setdefault("demo_questions_used", 0)
    st.markdown('<div id="demo"></div>', unsafe_allow_html=True)
    render_page_heading(
        "No account needed",
        "Try a live demo",
        "See a real Groq-generated question and feedback using a fictional sample resume.",
    )
    with st.container(border=True):
        st.markdown('<div class="app-card-title">Fictional sample profile</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="app-card-copy">Backend developer experience with Python, REST APIs, '
            'PostgreSQL, and a sample TaskFlow project. No uploaded resume or account is used.</p>',
            unsafe_allow_html=True,
        )
        st.info(
            "This demo makes live Groq requests, which may count toward your API usage. "
            "The sample resume is fictional. If you submit an answer, it is sent to Groq "
            "for feedback and may be sent again if you request an adaptive follow-up. "
            "Do not enter personal or confidential information. Demo activity stays in "
            "temporary app session memory and is not saved as an account or interview record. "
            f"The demo allows up to {DEMO_MAX_QUESTIONS} questions per session."
        )
        role = st.selectbox("Choose a practice role", ROLES, key="demo_role")
        if st.button("Generate demo question", key="demo_generate_question", type="primary"):
            if st.session_state["demo_questions_used"] >= DEMO_MAX_QUESTIONS:
                st.warning("This demo session has reached its question limit.")
            else:
                try:
                    with st.spinner("Generating a question with Groq..."):
                        question = generate_question(
                            role, DEMO_RESUME_DATA, [], "Medium"
                        )
                    st.session_state["demo_questions_used"] += 1
                    st.session_state["demo_session"] = {
                        "role": role,
                        "questions": [
                            {
                                "question": question["question"],
                                "topic": question["topic"],
                                "difficulty": question["difficulty"],
                                "answer": None,
                                "evaluation": None,
                            }
                        ],
                    }
                except LLMServiceError as error:
                    st.error(str(error))

    demo_session = st.session_state.get("demo_session")
    if not demo_session:
        return

    question_number = len(demo_session["questions"])
    current_question = demo_session["questions"][-1]
    with st.container(border=True):
        st.markdown(
            f'<div class="app-page-eyebrow">Question {question_number} · '
            f'{html.escape(current_question["difficulty"])}</div>'
            f'<h3 class="app-card-title">{html.escape(current_question["question"])}</h3>',
            unsafe_allow_html=True,
        )
        if current_question["evaluation"] is None:
            answer = st.text_area(
                "Your sample answer",
                key=f"demo_answer_{question_number}",
                height=140,
                placeholder="Write a short answer to try the live evaluation...",
            )
            consent = st.checkbox(
                "I understand this answer will be sent to Groq for feedback and may be "
                "included in an adaptive follow-up request.",
                key=f"demo_consent_{question_number}",
            )
            if st.button(
                "Evaluate my answer",
                key=f"demo_evaluate_{question_number}",
                type="primary",
            ):
                if not answer.strip():
                    st.error("Write an answer before requesting feedback.")
                elif not consent:
                    st.error("Please confirm before sending your answer to Groq.")
                else:
                    try:
                        with st.spinner("Evaluating your answer with Groq..."):
                            evaluation = evaluate_answer(
                                current_question["question"],
                                answer,
                                demo_session["role"],
                            )
                        current_question["answer"] = answer.strip()
                        current_question["evaluation"] = evaluation
                        st.rerun()
                    except LLMServiceError as error:
                        st.error(str(error))
        else:
            evaluation = current_question["evaluation"]
            score_column, feedback_column = st.columns([1, 3])
            score_column.metric("Answer score", f"{evaluation['score']:.1f}/10")
            with feedback_column:
                st.markdown("**Feedback**")
                st.write(evaluation["feedback"])
            strengths_column, improvement_column = st.columns(2)
            with strengths_column:
                st.markdown("**What went well**")
                for item in evaluation["strengths"]:
                    st.write(f"- {item}")
            with improvement_column:
                st.markdown("**What to improve**")
                for item in evaluation["improvement_suggestions"]:
                    st.write(f"- {item}")
            with st.expander("Example answer"):
                st.write(evaluation["ideal_answer"])

            if question_number < DEMO_MAX_QUESTIONS and st.button(
                "Generate an adaptive follow-up",
                key=f"demo_follow_up_{question_number}",
                type="primary",
            ):
                history = [
                    {
                        "question": item["question"],
                        "topic": item["topic"],
                        "difficulty": item["difficulty"],
                        "answer": item["answer"],
                        "evaluation": item["evaluation"],
                    }
                    for item in demo_session["questions"]
                ]
                score = evaluation["score"]
                difficulty = interview_service.next_difficulty(score)
                try:
                    with st.spinner("Generating an adaptive follow-up with Groq..."):
                        question = generate_question(
                            demo_session["role"],
                            DEMO_RESUME_DATA,
                            history,
                            difficulty,
                        )
                    demo_session["questions"].append(
                        {
                            "question": question["question"],
                            "topic": question["topic"],
                            "difficulty": question["difficulty"],
                            "answer": None,
                            "evaluation": None,
                        }
                    )
                    st.session_state["demo_questions_used"] += 1
                    st.rerun()
                except LLMServiceError as error:
                    st.error(str(error))
            elif question_number >= DEMO_MAX_QUESTIONS:
                st.info("You have reached the three-question limit for this demo session.")


def show_dashboard(user):
    render_page_heading(
        "Your workspace",
        f"Welcome back, {user['name']}",
        "A clear view of your practice, progress, and next steps.",
    )
    stats = database.dashboard_stats(user["id"])
    first, second = st.columns(2)
    first.metric("Interviews completed", stats["total"])
    second.metric(
        "Latest interview score",
        f"{stats['latest_score']:.1f}/100" if stats["latest_score"] is not None else "—",
    )
    st.markdown('<div class="app-section-title">Recent interviews</div>', unsafe_allow_html=True)
    interviews = database.list_interviews(user["id"])
    if not interviews:
        with st.container(border=True):
            st.markdown('<div class="app-card-title">Your interview history starts here</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="app-card-copy">Upload a resume, then start a practice interview '
                'to see your sessions and feedback here.</p>',
                unsafe_allow_html=True,
            )
            if st.button("Upload a resume", key="dashboard_upload_resume", type="primary"):
                navigate_to("Resume Management")
    else:
        for interview in interviews[:5]:
            score = (
                f"{interview['overall_score']:.1f}/100"
                if interview["overall_score"] is not None else interview["status"]
            )
            with st.container(border=True):
                row = st.columns([2.5, 1.2, 1.5])
                row[0].markdown(
                    f'<div class="app-card-title">{html.escape(interview["job_role"])}</div>'
                    f'<p class="app-card-copy">{html.escape(interview["started_at"])}</p>',
                    unsafe_allow_html=True,
                )
                row[1].markdown(
                    f'<span class="app-status">{html.escape(interview["interview_mode"])}</span>',
                    unsafe_allow_html=True,
                )
                row[2].markdown(
                    f'<span class="app-status">{html.escape(score)}</span>',
                    unsafe_allow_html=True,
                )
    actions = st.columns([1, 1, 4])
    with actions[0]:
        if st.button("Start an interview", key="dashboard_start_interview", type="primary"):
            navigate_to("Start Interview")
    with actions[1]:
        if st.button("View history", key="dashboard_view_history"):
            navigate_to("Interview History")


def show_resumes(user):
    render_page_heading(
        "Your preparation",
        "Resume management",
        "Add and review the resume information used to personalize your interview practice.",
    )
    with st.container(border=True):
        st.markdown('<div class="app-card-title">Upload a PDF resume</div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="app-card-copy">Your resume is analyzed to personalize interview questions. '
            'PDF text and extracted data are stored by this application.</p>',
            unsafe_allow_html=True,
        )
        uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
        if uploaded_file and st.button("Analyze resume", type="primary"):
            try:
                with st.spinner("Extracting and analyzing resume..."):
                    resume_service.process_resume(
                        user["id"], uploaded_file.name, uploaded_file.getvalue()
                    )
                st.success("Resume analyzed and saved.")
                st.rerun()
            except (ValueError, RuntimeError) as error:
                st.error(str(error))

    st.markdown('<div class="app-section-title">Saved resumes</div>', unsafe_allow_html=True)
    resumes = database.list_resumes(user["id"])
    if not resumes:
        with st.container(border=True):
            st.markdown('<div class="app-card-title">No resumes added yet</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="app-card-copy">Once you upload and analyze a PDF, it will appear here.</p>',
                unsafe_allow_html=True,
            )
    for resume in resumes:
        with st.expander(f"{resume['file_name']} · {resume['created_at']}"):
            parsed = json.loads(resume["parsed_data"])
            st.json(parsed)
            if st.button("Delete resume", key=f"delete_resume_{resume['id']}"):
                try:
                    resume_service.remove_resume(user["id"], resume["id"])
                except (ValueError, RuntimeError) as error:
                    st.error(str(error))
                else:
                    st.success("Resume and associated interview records deleted.")
                    st.rerun()
    if resumes and st.button("Start an interview", key="resume_start_interview", type="primary"):
        navigate_to("Start Interview")


def show_start_interview(user):
    render_page_heading(
        "Practice setup",
        "Start an interview",
        "Choose a resume, target role, and interview mode to begin a personalized session.",
    )
    resumes = database.list_resumes(user["id"])
    if not resumes:
        with st.container(border=True):
            st.markdown('<div class="app-card-title">A resume is needed to get started</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="app-card-copy">Upload and analyze a PDF resume before starting an interview.</p>',
                unsafe_allow_html=True,
            )
            if st.button("Go to resume management", key="start_upload_resume", type="primary"):
                navigate_to("Resume Management")
        return
    resume_by_id = {resume["id"]: resume for resume in resumes}
    mode = st.radio(
        "Interview mode",
        ["Text", "Video"],
        horizontal=True,
        key="new_interview_mode",
    )
    selected_avatar_id = None
    video_consent = False
    if mode == "Video":
        try:
            avatars = video_service.list_available_avatars()
        except RuntimeError as error:
            st.error(str(error))
            return
        avatar_by_id = {avatar["id"]: avatar for avatar in avatars}
        preferred_avatar = next(
            (
                avatar["id"] for avatar in avatars
                if "interviewer" in avatar.get("name", "").lower()
            ),
            next(
                (
                    avatar["id"] for avatar in avatars
                    if "jerome" in avatar.get("name", "").lower()
                ),
                avatars[0]["id"],
            ),
        )
        avatar_ids = list(avatar_by_id)
        selected_avatar_id = st.selectbox(
            "AI interviewer avatar",
            avatar_ids,
            index=avatar_ids.index(preferred_avatar),
            format_func=lambda avatar_id: avatar_by_id[avatar_id]["name"],
        )
        st.info(
            "Video uses Beyond Presence's managed interviewer. Your parsed resume "
            "summary and the video interview transcript are sent to Beyond Presence. "
            "Your Groq API key is not sent to them."
        )
        video_consent = st.checkbox(
            "I agree to share my resume summary and interview transcript with Beyond Presence."
        )
    with st.form("start_interview_form"):
        resume_id = st.selectbox(
            "Resume",
            list(resume_by_id),
            format_func=lambda value: resume_by_id[value]["file_name"],
        )
        role = st.selectbox("Target job role", ROLES)
        submitted = st.form_submit_button("Start interview", type="primary")
    if submitted:
        if mode == "Video" and not video_consent:
            st.error("Please confirm the video interview data-sharing notice to continue.")
            return
        try:
            with st.spinner("Preparing your personalized question..."):
                if mode == "Video":
                    interview_id, video_session = interview_service.start_video_interview(
                        user["id"], resume_id, role, selected_avatar_id
                    )
                    st.session_state["video_session_url"] = video_session["url"]
                else:
                    interview_id = interview_service.start_interview(
                        user["id"], resume_id, role, mode
                    )
            st.session_state["current_interview_id"] = interview_id
            st.session_state["page"] = "Current Interview"
            st.success("Interview started.")
            st.rerun()
        except (ValueError, RuntimeError) as error:
            st.error(str(error))


def show_report(report):
    st.subheader("Interview Performance Report")
    st.metric("Overall score", f"{report['overall_score']:.1f}/100")
    st.write(report["performance_summary"])
    columns = st.columns(2)
    with columns[0]:
        st.markdown("**Strengths**")
        for item in report["strengths"]:
            st.write(f"- {item}")
    with columns[1]:
        st.markdown("**Areas to improve**")
        for item in report["weaknesses"]:
            st.write(f"- {item}")
    st.markdown("**Recommendations**")
    for item in report["recommendations"]:
        st.write(f"- {item}")
    st.markdown("**Question-wise evaluation and ideal answers**")
    for item in report["question_evaluations"]:
        with st.expander(item["question"]):
            st.write(f"Your answer: {item['answer']}")
            st.write(f"Score: {item['evaluation']['score']}/10")
            st.write(item["evaluation"]["feedback"])
            st.write(f"Ideal answer: {item['evaluation']['ideal_answer']}")
    st.markdown("**Final assessment**")
    st.write(report["final_assessment"])


def show_current_interview(user):
    interview_id = st.session_state.get("current_interview_id")
    if not interview_id:
        render_page_heading(
            "Your session",
            "Current interview",
            "Continue an active interview or start a new practice session.",
        )
        active = [
            item for item in database.list_interviews(user["id"])
            if item["status"] == "Active"
        ]
        if not active:
            with st.container(border=True):
                st.markdown('<div class="app-card-title">No active interview</div>', unsafe_allow_html=True)
                st.markdown(
                    '<p class="app-card-copy">Start an interview when you are ready to practice.</p>',
                    unsafe_allow_html=True,
                )
                if st.button("Start an interview", key="current_start_interview", type="primary"):
                    navigate_to("Start Interview")
                if st.button("View interview history", key="current_view_history"):
                    navigate_to("Interview History")
            return
        st.markdown(
            '<p class="app-card-copy">Choose an active session from your interview history to continue.</p>',
            unsafe_allow_html=True,
        )
        if st.button("Go to interview history", key="current_go_history", type="primary"):
            navigate_to("Interview History")
        return
    bundle = interview_service.get_interview(user["id"], interview_id)
    if not bundle:
        render_page_heading(
            "Your session",
            "Interview not found",
            "This interview could not be loaded. Open your history to choose another session.",
        )
        if st.button("View interview history", key="missing_interview_history", type="primary"):
            navigate_to("Interview History")
        return
    interview = bundle["interview"]
    render_page_heading(
        "Current interview",
        f"{interview['job_role']} interview",
        "Stay focused on one question at a time. Your feedback is available after the interview.",
    )
    st.caption(f"Mode: {interview['interview_mode']} · Difficulty adapts to your answers.")
    if interview["status"] == "Completed":
        if bundle["report_data"]:
            show_report(json.loads(bundle["report_data"]))
        return
    if interview["interview_mode"] == "Video":
        show_video_interview(user, bundle)
        return
    try:
        bundle = interview_service.ensure_current_question(user["id"], interview_id)
    except (ValueError, RuntimeError) as error:
        st.error(str(error))
        return
    interview = bundle["interview"]
    questions = bundle["questions"]
    current_question = questions[-1]
    st.progress(min(len(questions) / 10, 1.0), text=f"Question {len(questions)}")
    st.subheader(current_question["question_text"])
    with st.form(f"answer_form_{current_question['id']}"):
        answer = st.text_area("Your answer", height=180)
        submitted = st.form_submit_button("Submit answer", type="primary")
    if submitted:
        try:
            with st.spinner("Evaluating your answer..."):
                interview_service.submit_answer(
                    user["id"], interview_id, current_question["id"], answer
                )
            st.rerun()
        except database.DuplicateResponseError:
            st.rerun()
        except (ValueError, RuntimeError) as error:
            st.error(str(error))
    if st.button("End interview and generate report", key=f"end_{interview_id}"):
        try:
            with st.spinner("Generating your report..."):
                report = report_service.complete_interview(user["id"], interview_id)
            st.session_state["completed_report"] = report
            st.rerun()
        except (ValueError, RuntimeError) as error:
            st.error(str(error))


def show_video_interview(user, bundle):
    interview = bundle["interview"]
    agent_id = interview.get("provider_agent_id")
    if not agent_id:
        st.error("This video interview has no Beyond Presence session. Start a new one.")
        return
    video_url = f"https://bey.chat/{agent_id}"
    st.info(
        "The video interviewer is powered by Beyond Presence. Please end the call "
        "inside the video window before generating your report. Groq evaluates the "
        "saved transcript afterwards; your Groq API key stays private."
    )
    safe_url = html.escape(video_url, quote=True)
    st.components.v1.html(
        f"""
        <iframe
            src="{safe_url}"
            title="Beyond Presence video interviewer"
            width="100%"
            height="650"
            frameborder="0"
            allow="camera; microphone; fullscreen"
            allowfullscreen
            style="border: 0; max-width: 100%;"
        ></iframe>
        """,
        height=670,
        scrolling=False,
    )
    st.link_button("Open video interview in a new tab", video_url)
    if st.button(
        "End video interview and generate report",
        key=f"finish_video_{interview['id']}",
        type="primary",
    ):
        try:
            with st.spinner("Loading transcript and evaluating your answers..."):
                report = report_service.complete_video_interview(
                    user["id"], interview["id"]
                )
            st.session_state["completed_report"] = report
            st.session_state.pop("current_interview_id", None)
            st.rerun()
        except (ValueError, RuntimeError) as error:
            st.error(str(error))


def show_history(user):
    render_page_heading(
        "Your progress",
        "Interview history",
        "Return to active sessions or review feedback from completed interviews.",
    )
    interviews = database.list_interviews(user["id"])
    if not interviews:
        with st.container(border=True):
            st.markdown('<div class="app-card-title">No interviews yet</div>', unsafe_allow_html=True)
            st.markdown(
                '<p class="app-card-copy">Start a practice interview and your sessions will be saved here.</p>',
                unsafe_allow_html=True,
            )
            if st.button("Start an interview", key="history_start_interview", type="primary"):
                navigate_to("Start Interview")
        return
    for interview in interviews:
        score = (
            f"{interview['overall_score']:.1f}/100"
            if interview["overall_score"] is not None else "In progress"
        )
        with st.expander(
            f"{interview['job_role']} · {interview['interview_mode']} · "
            f"{interview['started_at']} · {score}"
        ):
            if interview["status"] == "Active":
                if st.button("Continue interview", key=f"continue_{interview['id']}"):
                    st.session_state["current_interview_id"] = interview["id"]
                    st.session_state["page"] = "Current Interview"
                    st.rerun()
            else:
                bundle = interview_service.get_interview(user["id"], interview["id"])
                if bundle and bundle["report_data"]:
                    show_report(json.loads(bundle["report_data"]))


def show_profile(user):
    render_page_heading(
        "Account settings",
        "Profile",
        "Review your account details and update the name shown in your workspace.",
    )
    with st.container(border=True):
        st.markdown('<div class="app-card-title">Account email</div>', unsafe_allow_html=True)
        st.markdown(
            f'<p class="app-card-copy">{html.escape(user["email"])}</p>',
            unsafe_allow_html=True,
        )
    with st.form("profile_form"):
        name = st.text_input("Name", value=user["name"])
        submitted = st.form_submit_button("Save profile")
    if submitted:
        if not name.strip():
            st.error("Name is required.")
        elif database.update_user_name(user["id"], name):
            st.session_state["user"]["name"] = name.strip()
            st.success("Profile updated.")
            st.rerun()
    if st.button("Manage resumes", key="profile_manage_resumes"):
        navigate_to("Resume Management")


def main():
    st.set_page_config(page_title="AI Interviewer", page_icon="🎙️", layout="wide")
    load_configuration()
    try:
        initialize_database(os.getenv("DATABASE_URL", "").strip())
    except RuntimeError as error:
        st.error(str(error))
        st.stop()
    if "user" not in st.session_state:
        show_authentication()
        return
    user = st.session_state["user"]
    render_app_styles()
    page = render_app_navigation(user)
    if page not in {page_name for page_name, _ in APP_PAGES}:
        page = "Dashboard"
        st.session_state["page"] = page
    if page == "Dashboard":
        show_dashboard(user)
    elif page == "Resume Management":
        show_resumes(user)
    elif page == "Start Interview":
        show_start_interview(user)
    elif page == "Current Interview":
        show_current_interview(user)
    elif page == "Interview History":
        show_history(user)
    elif page == "Profile Management":
        show_profile(user)
    completed_report = st.session_state.pop("completed_report", None)
    if completed_report:
        show_report(completed_report)


if __name__ == "__main__":
    main()
