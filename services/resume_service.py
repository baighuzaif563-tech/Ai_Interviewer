import json
from io import BytesIO
from pathlib import Path
import uuid

from pypdf import PdfReader
from pypdf.errors import PdfReadError

import database
from services.llm_service import analyze_resume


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
    resume_dir = Path("data") / "resumes"
    resume_dir.mkdir(parents=True, exist_ok=True)
    stored_path = resume_dir / f"{resume_id}.pdf"
    stored_path.write_bytes(file_bytes)
    try:
        database.add_resume(
            user_id,
            file_name,
            str(stored_path),
            text,
            json.dumps(parsed, ensure_ascii=False),
            resume_id=resume_id,
        )
    except Exception:
        stored_path.unlink(missing_ok=True)
        raise
    return resume_id, parsed


def remove_resume(user_id, resume_id):
    file_path = database.delete_resume(user_id, resume_id)
    if file_path:
        path = Path(file_path)
        if path.is_file():
            path.unlink()
