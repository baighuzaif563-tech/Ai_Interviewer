import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

import database


SUPABASE_PATH_PREFIX = "supabase://"
REQUEST_TIMEOUT_SECONDS = 30


class ResumeStorageError(RuntimeError):
    pass


def _supabase_settings():
    project_url = os.getenv("SUPABASE_URL", "").strip()
    service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if bool(project_url) != bool(service_key):
        raise RuntimeError(
            "Configure both SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY."
        )
    if not project_url:
        return None
    bucket = os.getenv("SUPABASE_STORAGE_BUCKET", "resumes").strip()
    if not bucket:
        raise RuntimeError("SUPABASE_STORAGE_BUCKET cannot be empty.")
    return project_url.rstrip("/"), service_key, bucket


def validate_configuration():
    if database.uses_postgresql() and not _supabase_settings():
        raise RuntimeError(
            "PostgreSQL deployments also require Supabase Storage settings "
            "for persistent resume PDFs."
        )


def _supabase_request(method, object_path, body):
    settings = _supabase_settings()
    if not settings:
        raise RuntimeError(
            "Configure SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY to use "
            "Supabase Storage."
        )
    project_url, service_key, bucket = settings
    endpoint = (
        f"{project_url}/storage/v1/object/{quote(bucket, safe='')}"
    )
    if method == "POST":
        endpoint += "/" + quote(object_path, safe="/")
    elif method != "DELETE":
        raise ValueError(f"Unsupported Supabase Storage method: {method}")

    headers = {
        "Authorization": f"Bearer {service_key}",
        "apikey": service_key,
        "Content-Type": "application/pdf" if method == "POST" else "application/json",
    }
    if method == "POST":
        headers["x-upsert"] = "false"
    request = Request(endpoint, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            response.read()
    except HTTPError as error:
        raise ResumeStorageError(
            f"Supabase Storage request failed (HTTP {error.code}). "
            "Check the private bucket name and service-role key."
        ) from error
    except (TimeoutError, URLError) as error:
        raise ResumeStorageError(
            "Could not reach Supabase Storage. Check the project URL and connection."
        ) from error


def store_resume(user_id, resume_id, file_bytes):
    settings = _supabase_settings()
    if settings:
        object_path = f"{user_id}/{resume_id}.pdf"
        _supabase_request("POST", object_path, file_bytes)
        return f"{SUPABASE_PATH_PREFIX}{object_path}"

    file_path = Path("data") / "resumes" / f"{resume_id}.pdf"
    file_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        file_path.write_bytes(file_bytes)
    except OSError as error:
        raise ResumeStorageError("Could not save the uploaded PDF locally.") from error
    return str(file_path)


def delete_resume(file_path):
    if not file_path:
        return
    if file_path.startswith(SUPABASE_PATH_PREFIX):
        object_path = file_path[len(SUPABASE_PATH_PREFIX):]
        _supabase_request(
            "DELETE",
            object_path,
            json.dumps({"prefixes": [object_path]}).encode("utf-8"),
        )
        return
    Path(file_path).unlink(missing_ok=True)
