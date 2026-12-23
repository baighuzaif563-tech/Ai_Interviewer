import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_BASE_URL = "https://api.bey.dev/v1"
WEB_BASE_URL = "https://bey.chat"
REQUEST_TIMEOUT_SECONDS = 30


class VideoServiceError(RuntimeError):
    pass


def _api_request(method, path, payload=None):
    api_key = os.getenv("BEYOND_PRESENCE_API_KEY", "").strip()
    if not api_key:
        raise VideoServiceError("Set BEYOND_PRESENCE_API_KEY to use video interviews.")

    body = None
    headers = {
        "Accept": "application/json",
        "x-api-key": api_key,
    }
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = Request(f"{API_BASE_URL}{path}", data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            response_body = response.read()
            return json.loads(response_body.decode("utf-8")) if response_body else None
    except HTTPError as error:
        try:
            error_body = json.loads(error.read().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            error_body = {}
        detail = error_body.get("detail")
        if error.code == 401:
            message = "Beyond Presence rejected the API key. Check BEYOND_PRESENCE_API_KEY."
        elif error.code == 402:
            message = "Beyond Presence plan or usage limit prevents this video request."
        elif error.code == 429:
            message = "Beyond Presence has reached its concurrent video session limit."
        else:
            message = (
                f"Beyond Presence request failed (HTTP {error.code})."
                + (f" {detail}" if isinstance(detail, str) else "")
            )
        raise VideoServiceError(message) from error
    except (TimeoutError, URLError) as error:
        raise VideoServiceError(
            "Could not reach Beyond Presence. Check your internet connection and retry."
        ) from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise VideoServiceError("Beyond Presence returned an invalid response.") from error


def list_available_avatars():
    avatars = []
    cursor = None
    while True:
        query = {"limit": 50}
        if cursor:
            query["cursor"] = cursor
        page = _api_request("GET", f"/avatars?{urlencode(query)}")
        if not isinstance(page, dict) or not isinstance(page.get("data"), list):
            raise VideoServiceError("Beyond Presence returned an invalid avatar list.")
        avatars.extend(
            avatar for avatar in page["data"]
            if isinstance(avatar, dict) and avatar.get("status") == "available"
        )
        if not page.get("has_more"):
            break
        cursor = page.get("next_cursor")
        if not isinstance(cursor, str) or not cursor:
            raise VideoServiceError("Beyond Presence returned an invalid avatar page.")
    if not avatars:
        raise VideoServiceError(
            "Your Beyond Presence account has no available avatars. Check the avatar status in Beyond Presence Studio."
        )
    return avatars


def create_video_session(job_role, resume_data, first_question, avatar_id=None):
    avatars = list_available_avatars()
    if avatar_id:
        avatar = next((item for item in avatars if item.get("id") == avatar_id), None)
        if not avatar:
            raise VideoServiceError("Select an available Beyond Presence avatar.")
    else:
        avatar = next(
            (item for item in avatars if "interviewer" in item.get("name", "").lower()),
            None,
        )
        avatar = avatar or next(
            (item for item in avatars if "jerome" in item.get("name", "").lower()),
            avatars[0],
        )

    resume_summary = json.dumps(resume_data, ensure_ascii=False)
    if len(resume_summary) > 4000:
        resume_summary = resume_summary[:4000]
    system_prompt = (
        "You are a professional technical interviewer conducting a realistic mock interview. "
        f"The candidate is interviewing for the {job_role} role. Use this parsed resume "
        f"summary only as interview context: {resume_summary}\n\n"
        "Ask one technical question at a time. Start with the provided first question. "
        "After each candidate response, give only a short neutral acknowledgement and then "
        "ask one new, role-relevant follow-up question adapted to the quality of that answer. "
        "Increase difficulty after strong answers and simplify or clarify after weak answers. "
        "Do not repeat questions. Do not reveal scores, detailed feedback, or ideal answers "
        "during the interview. Do not invent resume details. Keep the interview focused on "
        "the selected job role."
    )
    greeting = (
        "Hello, and welcome to your technical mock interview. "
        f"Let's begin: {first_question}"
    )
    result = _api_request(
        "POST",
        "/agents",
        {
            "name": f"{job_role} Mock Interview",
            "avatar_id": avatar["id"],
            "system_prompt": system_prompt,
            "language": "en",
            "greeting": greeting,
        },
    )
    if not isinstance(result, dict) or not isinstance(result.get("id"), str):
        raise VideoServiceError("Beyond Presence did not return a video interviewer.")
    return {
        "agent_id": result["id"],
        "agent_name": avatar.get("name", "AI interviewer"),
        "url": f"{WEB_BASE_URL}/{result['id']}",
    }


def get_completed_transcript(agent_id):
    cursor = None
    matching_conversations = []
    for _ in range(10):
        query = {"limit": 50}
        if cursor:
            query["cursor"] = cursor
        page = _api_request(
            "GET", f"/conversations?{urlencode(query)}"
        )
        if not isinstance(page, dict) or not isinstance(page.get("data"), list):
            raise VideoServiceError("Beyond Presence returned an invalid conversation list.")
        matching_conversations.extend(
            item for item in page["data"]
            if isinstance(item, dict) and item.get("agent_id") == agent_id
        )
        if not page.get("has_more"):
            break
        cursor = page.get("next_cursor")
        if not isinstance(cursor, str) or not cursor:
            raise VideoServiceError("Beyond Presence returned an invalid conversation page.")
    else:
        raise VideoServiceError(
            "The video transcript was not found in the latest Beyond Presence conversations."
        )
    if not matching_conversations:
        raise VideoServiceError(
            "No video conversation was found yet. Start the call and try again after it ends."
        )

    conversation = matching_conversations[0]
    status = conversation.get("status", {})
    if not isinstance(status, dict) or status.get("type") != "completed":
        raise VideoServiceError(
            "End the video call in the interviewer window first, then generate your report."
        )
    messages = _api_request("GET", f"/conversations/{conversation['id']}/messages")
    if not isinstance(messages, list):
        raise VideoServiceError("Beyond Presence returned an invalid video transcript.")
    return messages


def transcript_question_answer_pairs(messages):
    turns = []
    for message in messages:
        if not isinstance(message, dict):
            continue
        sender = message.get("sender")
        text = message.get("message")
        if sender not in ("ai", "user") or not isinstance(text, str) or not text.strip():
            continue
        text = text.strip()
        if turns and turns[-1]["sender"] == sender:
            turns[-1]["message"] += "\n" + text
        else:
            turns.append({"sender": sender, "message": text})

    pairs = []
    pending_question = None
    for turn in turns:
        if turn["sender"] == "ai":
            pending_question = turn["message"]
        elif pending_question:
            pairs.append({"question": pending_question, "answer": turn["message"]})
            pending_question = None
    return pairs
