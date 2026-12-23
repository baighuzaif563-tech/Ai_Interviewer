import json
from statistics import mean

import database
from services.llm_service import evaluate_answer, generate_report
from services.video_service import get_completed_transcript, transcript_question_answer_pairs


def complete_interview(user_id, interview_id):
    bundle = database.get_interview_bundle(user_id, interview_id)
    if not bundle or bundle["interview"]["status"] != "Active":
        raise ValueError("This interview is not active or is unavailable.")
    answered = [item for item in bundle["questions"] if item["answer_text"] is not None]
    if not answered:
        raise ValueError("Answer at least one question before ending the interview.")
    evaluations = [
        {
            "question": item["question_text"],
            "topic": item["topic"],
            "difficulty": item["difficulty"],
            "answer": item["answer_text"],
            "evaluation": json.loads(item["evaluation_data"]),
        }
        for item in answered
    ]
    report_data = generate_report(bundle["interview"]["job_role"], evaluations)
    overall_score = round(mean(float(item["score"]) for item in answered) * 10, 1)
    report_data["overall_score"] = overall_score
    report_data["total_questions"] = len(bundle["questions"])
    report_data["questions_attempted"] = len(answered)
    report_data["question_evaluations"] = evaluations
    report = {
        "overall_score": overall_score,
        "strengths_json": json.dumps(report_data["strengths"], ensure_ascii=False),
        "weaknesses_json": json.dumps(report_data["weaknesses"], ensure_ascii=False),
        "recommendations_json": json.dumps(report_data["recommendations"], ensure_ascii=False),
        "report_json": json.dumps(report_data, ensure_ascii=False),
    }
    database.complete_interview(user_id, interview_id, report)
    return report_data


def complete_video_interview(user_id, interview_id):
    bundle = database.get_interview_bundle(user_id, interview_id)
    if not bundle or bundle["interview"]["status"] != "Active":
        raise ValueError("This interview is not active or is unavailable.")
    interview = bundle["interview"]
    if interview["interview_mode"] != "Video" or not interview["provider_agent_id"]:
        raise ValueError("This video interview does not have an active Beyond Presence session.")

    messages = get_completed_transcript(interview["provider_agent_id"])
    pairs = transcript_question_answer_pairs(messages)
    if not pairs:
        raise ValueError("No interview answers were found in the video transcript.")

    questions = bundle["questions"]
    for index, pair in enumerate(pairs):
        if index < len(questions):
            question = questions[index]
            if question["answer_text"] is not None:
                continue
        else:
            question_id = database.add_question(
                interview_id,
                pair["question"],
                interview["job_role"],
                "Medium",
                index + 1,
            )
            question = {
                "id": question_id,
                "question_text": pair["question"],
                "answer_text": None,
            }
            questions.append(question)
        evaluation = evaluate_answer(
            question["question_text"],
            pair["answer"],
            interview["job_role"],
        )
        evaluation_data = dict(evaluation)
        evaluation_data["evaluation_json"] = json.dumps(evaluation, ensure_ascii=False)
        database.add_response(
            question["id"],
            interview_id,
            pair["answer"],
            evaluation_data,
        )

    return complete_interview(user_id, interview_id)
