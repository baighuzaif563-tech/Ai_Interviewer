import json
from io import BytesIO
import uuid

from pypdf import PdfReader
from pypdf.errors import PdfReadError

import database
from services.llm_service import analyze_resume
from services import resume_storage


def process_resume(user_id, file_name, file_bytes):
    if not file_name.lower().endswith(".pdf") or not file_bytes.startswith(b"%PDF-"):
        raise ValueError("Upload a valid PDF resume.")
    try:
        reader = PdfReader(BytesIO(file_bytes))
        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")
        text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    except PdfReadError as error:
        raise ValueError("The uploaded PDF could not be read.") from error
    if not text:
        raise ValueError("No readable text was found in the PDF. Upload another resume.")
    parsed = analyze_resume(text)
    resume_id = str(uuid.uuid4())
    stored_path = resume_storage.store_resume(user_id, resume_id, file_bytes)
    try:
        database.add_resume(
            user_id,
            file_name,
            stored_path,
            text,
            json.dumps(parsed, ensure_ascii=False),
            resume_id=resume_id,
        )
    except Exception as error:
        try:
            resume_storage.delete_resume(stored_path)
        except resume_storage.ResumeStorageError as cleanup_error:
            raise resume_storage.ResumeStorageError(
                "The resume record could not be saved, and its uploaded file "
                f"could not be removed: {cleanup_error}"
            ) from error
        raise
    return resume_id, parsed


def remove_resume(user_id, resume_id):
    resume = database.get_resume(user_id, resume_id)
    if not resume:
        return
    resume_storage.delete_resume(resume["file_path"])
    database.delete_resume(user_id, resume_id)
