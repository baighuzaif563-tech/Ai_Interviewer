import json
import sqlite3

import database
from services.llm_service import evaluate_answer, generate_question
from services.video_service import create_video_session


def _history(questions):
    history = []
    for question in questions:
        item = {
            "question": question["question_text"],
            "topic": question["topic"],
            "difficulty": question["difficulty"],
        }
        if question["answer_text"] is not None:
            item["answer"] = question["answer_text"]
            item["evaluation"] = json.loads(question["evaluation_data"])
        history.append(item)
    return history


def _difficulty(questions):
    answered = [question for question in questions if question["score"] is not None]
    if not answered:
        return next_difficulty(None)
    return next_difficulty(answered[-1]["score"])


def next_difficulty(score):
    if score is None:
        return "Medium"
    latest_score = float(score)
    if latest_score >= 8:
        return "Hard"
    if latest_score < 5:
        return "Easy"
    return "Medium"


def start_interview(user_id, resume_id, role, mode):
    resume = database.get_resume(user_id, resume_id)
    if not resume:
        raise ValueError("Select one of your saved resumes.")
    resume_data = json.loads(resume["parsed_data"])
    first_question = generate_question(role, resume_data, [], "Medium")
    interview_id = database.create_interview(user_id, resume_id, role, mode)
    database.add_question(
        interview_id, first_question["question"], first_question["topic"],
        first_question["difficulty"], 1,
    )
    return interview_id


def start_video_interview(user_id, resume_id, role, avatar_id):
    resume = database.get_resume(user_id, resume_id)
    if not resume:
        raise ValueError("Select one of your saved resumes.")
    resume_data = json.loads(resume["parsed_data"])
    first_question = generate_question(role, resume_data, [], "Medium")
    interview_id = database.create_interview(user_id, resume_id, role, "Video")
    try:
        video_session = create_video_session(
            role, resume_data, first_question["question"], avatar_id
        )
        database.set_provider_agent(
            interview_id, user_id, video_session["agent_id"]
        )
        database.add_question(
            interview_id,
            first_question["question"],
            first_question["topic"],
            first_question["difficulty"],
            1,
        )
    except (RuntimeError, ValueError, sqlite3.Error):
        database.fail_interview(user_id, interview_id)
        raise
    return interview_id, video_session


def get_interview(user_id, interview_id):
    return database.get_interview_bundle(user_id, interview_id)


def ensure_current_question(user_id, interview_id):
    bundle = get_interview(user_id, interview_id)
    if not bundle:
        raise ValueError("Interview not found.")
    interview = bundle["interview"]
    if interview["status"] != "Active":
        return bundle
    questions = bundle["questions"]
    if questions and questions[-1]["answer_text"] is None:
        return bundle
    history = _history(questions)
    question = generate_question(
        interview["job_role"],
        json.loads(interview["resume_data"]),
        history,
        _difficulty(questions),
    )
    database.add_question(
        interview_id,
        question["question"],
        question["topic"],
        question["difficulty"],
        len(questions) + 1,
    )
    return get_interview(user_id, interview_id)


def submit_answer(user_id, interview_id, question_id, answer):
    if not answer.strip():
        raise ValueError("Enter an answer before submitting.")
    bundle = get_interview(user_id, interview_id)
    if not bundle or bundle["interview"]["status"] != "Active":
        raise ValueError("This interview is not active or is unavailable.")
    question = next(
        (item for item in bundle["questions"] if item["id"] == question_id), None
    )
    if not question or question["answer_text"] is not None:
        raise database.DuplicateResponseError("Your answer was already saved.")
    evaluation = evaluate_answer(
        question["question_text"], answer, bundle["interview"]["job_role"]
    )
    evaluation_data = dict(evaluation)
    evaluation_data["evaluation_json"] = json.dumps(evaluation, ensure_ascii=False)
    database.add_response(question_id, interview_id, answer.strip(), evaluation_data)
    return evaluation
