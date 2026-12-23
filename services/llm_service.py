import json
import os

from groq import APIError, Groq


class LLMServiceError(RuntimeError):
    pass


DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"


def _api_error_message(status_code):
    if status_code == 401:
        return "Groq rejected the API key. Check GROQ_API_KEY in .env."
    if status_code == 403:
        return "Groq denied this request. Check model access, account permissions, or network restrictions."
    if status_code == 429:
        return "Groq is rate-limiting requests. Wait a moment, then try again."
    if status_code is None:
        return "Could not connect to Groq. Check your internet connection and try again."
    if status_code >= 500:
        return f"Groq is temporarily unavailable (HTTP {status_code}). Please try again shortly."
    return (
        f"Groq rejected the request (HTTP {status_code}). "
        "Check the selected model and try again."
    )


def _request_json(system_prompt, user_prompt):
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    model = os.getenv("GROQ_MODEL", "").strip() or DEFAULT_GROQ_MODEL
    if not api_key:
        raise LLMServiceError("Set GROQ_API_KEY before using AI features.")
    client = Groq(api_key=api_key, timeout=45, max_retries=2)
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
    except APIError as error:
        status_code = getattr(error, "status_code", None)
        raise LLMServiceError(_api_error_message(status_code)) from error
    content = response.choices[0].message.content
    try:
        result = json.loads(content)
    except (TypeError, json.JSONDecodeError) as error:
        raise LLMServiceError("Groq returned invalid JSON. Please retry the request.") from error
    if not isinstance(result, dict):
        raise LLMServiceError("Groq returned an unexpected response. Please retry the request.")
    return result


def analyze_resume(resume_text):
    result = _request_json(
        "You analyze resumes. Return only valid JSON with skills (array of strings), "
        "projects (array of objects with name, technologies, description), experience "
        "(array), education (array), languages (array), frameworks (array), and tools "
        "(array). Do not invent details missing from the resume.",
        "Analyze this resume and extract its information:\n\n" + resume_text,
    )
    required = ("skills", "projects", "experience", "education", "languages", "frameworks", "tools")
    if any(not isinstance(result.get(key), list) for key in required):
        raise LLMServiceError("Resume analysis did not include all required structured fields.")
    return result


def generate_question(role, resume_data, history, difficulty):
    result = _request_json(
        "You are a technical interviewer. Generate one personalized interview question. "
        "Use resume evidence and the selected role. Adapt to the candidate's previous "
        "answers and the requested difficulty. Do not repeat previous questions. Return "
        "JSON with question, topic, difficulty, and reason.",
        json.dumps(
            {
                "role": role,
                "resume": resume_data,
                "previous_questions_and_evaluations": history,
                "difficulty": difficulty,
            },
            ensure_ascii=False,
        ),
    )
    if not all(isinstance(result.get(key), str) and result[key].strip()
               for key in ("question", "topic", "difficulty", "reason")):
        raise LLMServiceError("Question generation returned incomplete data.")
    if result["difficulty"].lower() not in ("easy", "medium", "hard"):
        raise LLMServiceError("Question generation returned an invalid difficulty.")
    result["difficulty"] = result["difficulty"].capitalize()
    return result


def evaluate_answer(question, answer, role):
    result = _request_json(
        "Evaluate the meaning of the candidate's answer, not exact keyword matches. "
        "Score each item from 0 to 10. Return JSON with score (0-10), max_score (10), "
        "technical_accuracy, conceptual_understanding, completeness, relevance, "
        "problem_solving, communication (each 0-10), correct_concepts (array), "
        "missing_concepts (array), incorrect_statements (array), strengths (array), "
        "weaknesses (array), improvement_suggestions (array), feedback, and ideal_answer.",
        json.dumps(
            {"role": role, "question": question, "candidate_answer": answer},
            ensure_ascii=False,
        ),
    )
    score_fields = (
        "score", "technical_accuracy", "conceptual_understanding", "completeness",
        "relevance", "problem_solving", "communication",
    )
    for field in score_fields:
        value = result.get(field)
        if not isinstance(value, (int, float)) or not 0 <= value <= 10:
            raise LLMServiceError("Answer evaluation returned an invalid score.")
    for field in (
        "correct_concepts", "missing_concepts", "incorrect_statements",
        "strengths", "weaknesses", "improvement_suggestions",
    ):
        if not isinstance(result.get(field), list):
            raise LLMServiceError("Answer evaluation returned incomplete feedback.")
    if not all(isinstance(result.get(field), str) for field in ("feedback", "ideal_answer")):
        raise LLMServiceError("Answer evaluation returned incomplete feedback.")
    result["max_score"] = 10
    return result


def generate_report(role, evaluations):
    result = _request_json(
        "Summarize a completed technical interview. Return JSON with strengths (array of "
        "strings), weaknesses (array of strings), recommendations (array of strings), "
        "topic_scores (array of objects with topic and score), performance_summary, and "
        "final_assessment. Use only evidence in the supplied evaluations.",
        json.dumps({"role": role, "evaluations": evaluations}, ensure_ascii=False),
    )
    required = ("strengths", "weaknesses", "recommendations", "topic_scores")
    if any(not isinstance(result.get(field), list) for field in required):
        raise LLMServiceError("Report generation returned incomplete data.")
    if not all(isinstance(result.get(field), str)
               for field in ("performance_summary", "final_assessment")):
        raise LLMServiceError("Report generation returned incomplete data.")
    return result
