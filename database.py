import os
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


POSTGRES_SCHEMA_LOCK_KEY = 1380270930


class DuplicateResponseError(ValueError):
    pass


class DuplicateUserEmailError(ValueError):
    pass


class _ConnectionAdapter:
    def __init__(self, connection, postgres):
        self._connection = connection
        self._postgres = postgres

    def execute(self, query, parameters=()):
        if self._postgres:
            query = query.replace("?", "%s")
        return self._connection.execute(query, parameters)

    def __getattr__(self, name):
        return getattr(self._connection, name)


def uses_postgresql():
    database_url = os.getenv("DATABASE_URL", "").strip()
    return database_url.startswith(("postgresql://", "postgres://"))


def _database_path():
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        return Path("data") / "ai_interviewer.db"
    if not database_url.startswith("sqlite:///"):
        raise RuntimeError(
            "DATABASE_URL must be a SQLite URL or a PostgreSQL connection URL."
        )
    return Path(database_url[len("sqlite:///"):])


def validate_configuration():
    app_env = os.getenv("APP_ENV", "development").strip().lower()
    if app_env == "production" and not uses_postgresql():
        raise RuntimeError(
            "Production requires a persistent PostgreSQL DATABASE_URL. "
            "Configure the Supabase connection string in Streamlit secrets."
        )


@contextmanager
def get_connection():
    postgres = uses_postgresql()
    if postgres:
        database_url = os.getenv("DATABASE_URL", "").strip()
        try:
            connection = psycopg.connect(
                database_url,
                row_factory=dict_row,
                prepare_threshold=None,
                sslmode="require",
            )
        except psycopg.Error as error:
            raise RuntimeError(
                "Could not connect to PostgreSQL. Verify DATABASE_URL and that "
                "the Supabase project is active."
            ) from error
    else:
        path = _database_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(str(path), timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
    connection = _ConnectionAdapter(connection, postgres)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    timestamp_type = "TIMESTAMPTZ" if uses_postgresql() else "TEXT"
    email_column = (
        "email TEXT NOT NULL"
        if uses_postgresql()
        else "email TEXT NOT NULL UNIQUE COLLATE NOCASE"
    )
    with get_connection() as connection:
        schema = f"""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                {email_column},
                password_hash TEXT NOT NULL,
                created_at {timestamp_type} NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS resumes (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                extracted_text TEXT NOT NULL,
                parsed_data TEXT NOT NULL,
                created_at {timestamp_type} NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS interviews (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                resume_id TEXT NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
                job_role TEXT NOT NULL,
                interview_mode TEXT NOT NULL CHECK (interview_mode IN ('Text', 'Video')),
                difficulty TEXT NOT NULL DEFAULT 'Mixed',
                status TEXT NOT NULL DEFAULT 'Created',
                overall_score REAL,
                provider_agent_id TEXT,
                started_at {timestamp_type} NOT NULL DEFAULT CURRENT_TIMESTAMP,
                completed_at {timestamp_type}
            );
            CREATE TABLE IF NOT EXISTS questions (
                id TEXT PRIMARY KEY,
                interview_id TEXT NOT NULL REFERENCES interviews(id) ON DELETE CASCADE,
                question_text TEXT NOT NULL,
                topic TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                question_number INTEGER NOT NULL,
                created_at {timestamp_type} NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(interview_id, question_number)
            );
            CREATE TABLE IF NOT EXISTS responses (
                id TEXT PRIMARY KEY,
                question_id TEXT NOT NULL UNIQUE REFERENCES questions(id) ON DELETE CASCADE,
                interview_id TEXT NOT NULL REFERENCES interviews(id) ON DELETE CASCADE,
                answer_text TEXT NOT NULL,
                score REAL NOT NULL,
                feedback TEXT NOT NULL,
                ideal_answer TEXT NOT NULL,
                evaluation_data TEXT NOT NULL,
                created_at {timestamp_type} NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY,
                interview_id TEXT NOT NULL UNIQUE REFERENCES interviews(id) ON DELETE CASCADE,
                overall_score REAL NOT NULL,
                strengths TEXT NOT NULL,
                weaknesses TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                report_data TEXT NOT NULL,
                created_at {timestamp_type} NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_resumes_user ON resumes(user_id);
            CREATE INDEX IF NOT EXISTS idx_interviews_user ON interviews(user_id);
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_lower
                ON users (LOWER(email));
            """
        if uses_postgresql():
            connection.execute(
                "SELECT pg_advisory_xact_lock(?)",
                (POSTGRES_SCHEMA_LOCK_KEY,),
            )
            for statement in schema.split(";"):
                if statement.strip():
                    connection.execute(statement)
            connection.execute(
                "ALTER TABLE interviews "
                "ADD COLUMN IF NOT EXISTS provider_agent_id TEXT"
            )
        else:
            connection.executescript(schema)
            interview_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(interviews)"
                ).fetchall()
            }
            if "provider_agent_id" not in interview_columns:
                connection.execute(
                    "ALTER TABLE interviews ADD COLUMN provider_agent_id TEXT"
                )


def create_user(name, email, password_hash):
    user_id = str(uuid.uuid4())
    try:
        with get_connection() as connection:
            connection.execute(
                "INSERT INTO users (id, name, email, password_hash) "
                "VALUES (?, ?, ?, ?)",
                (user_id, name.strip(), email.strip().lower(), password_hash),
            )
    except sqlite3.IntegrityError as error:
        if "idx_users_email_lower" in str(error) or "users.email" in str(error).lower():
            raise DuplicateUserEmailError(
                "An account with this email already exists."
            ) from error
        raise
    except psycopg.IntegrityError as error:
        if getattr(error.diag, "constraint_name", None) == "idx_users_email_lower":
            raise DuplicateUserEmailError(
                "An account with this email already exists."
            ) from error
        raise
    return get_user_by_email(email)


def get_user_by_email(email):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
    return dict(row) if row else None


def update_user_name(user_id, name):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE users SET name = ? WHERE id = ?",
            (name.strip(), user_id),
        )
    return cursor.rowcount == 1


def add_resume(user_id, file_name, file_path, extracted_text, parsed_data, resume_id=None):
    resume_id = resume_id or str(uuid.uuid4())
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO resumes
               (id, user_id, file_name, file_path, extracted_text, parsed_data)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (resume_id, user_id, file_name, file_path, extracted_text, parsed_data),
        )
    return resume_id


def list_resumes(user_id):
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT id, file_name, parsed_data, created_at
               FROM resumes WHERE user_id = ? ORDER BY created_at DESC""",
            (user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_resume(user_id, resume_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM resumes WHERE id = ? AND user_id = ?",
            (resume_id, user_id),
        ).fetchone()
    return dict(row) if row else None


def delete_resume(user_id, resume_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT file_path FROM resumes WHERE id = ? AND user_id = ?",
            (resume_id, user_id),
        ).fetchone()
        if not row:
            return None
        connection.execute(
            "DELETE FROM resumes WHERE id = ? AND user_id = ?",
            (resume_id, user_id),
        )
    return row["file_path"]


def create_interview(user_id, resume_id, job_role, interview_mode):
    interview_id = str(uuid.uuid4())
    with get_connection() as connection:
        cursor = connection.execute(
            """INSERT INTO interviews
               (id, user_id, resume_id, job_role, interview_mode, status)
               SELECT ?, ?, id, ?, ?, 'Active'
               FROM resumes WHERE id = ? AND user_id = ?""",
            (interview_id, user_id, job_role, interview_mode, resume_id, user_id),
        )
        if cursor.rowcount != 1:
            raise ValueError("The selected resume is not available for this user.")
    return interview_id


def set_provider_agent(interview_id, user_id, agent_id):
    with get_connection() as connection:
        cursor = connection.execute(
            """UPDATE interviews SET provider_agent_id = ?
               WHERE id = ? AND user_id = ? AND interview_mode = 'Video'
                 AND status = 'Active'""",
            (agent_id, interview_id, user_id),
        )
    if cursor.rowcount != 1:
        raise ValueError("The video interview is no longer active.")


def fail_interview(user_id, interview_id):
    with get_connection() as connection:
        connection.execute(
            """UPDATE interviews SET status = 'Failed'
               WHERE id = ? AND user_id = ? AND status = 'Active'""",
            (interview_id, user_id),
        )


def get_interview(user_id, interview_id):
    with get_connection() as connection:
        row = connection.execute(
            """SELECT i.*, r.parsed_data AS resume_data
               FROM interviews i JOIN resumes r ON r.id = i.resume_id
               WHERE i.id = ? AND i.user_id = ?""",
            (interview_id, user_id),
        ).fetchone()
    return dict(row) if row else None


def add_question(interview_id, question_text, topic, difficulty, question_number):
    question_id = str(uuid.uuid4())
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO questions
               (id, interview_id, question_text, topic, difficulty, question_number)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (question_id, interview_id, question_text, topic, difficulty, question_number),
        )
    return question_id


def add_response(question_id, interview_id, answer_text, evaluation_data):
    response_id = str(uuid.uuid4())
    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """INSERT INTO responses
                   (id, question_id, interview_id, answer_text, score, feedback,
                    ideal_answer, evaluation_data)
                   SELECT ?, q.id, q.interview_id, ?, ?, ?, ?, ?
                   FROM questions q
                   JOIN interviews i ON i.id = q.interview_id
                   WHERE q.id = ? AND i.id = ? AND i.status = 'Active'""",
                (
                    response_id,
                    answer_text,
                    evaluation_data["score"],
                    evaluation_data["feedback"],
                    evaluation_data["ideal_answer"],
                    evaluation_data["evaluation_json"],
                    question_id,
                    interview_id,
                ),
            )
            if cursor.rowcount != 1:
                raise ValueError("This question is unavailable for this interview.")
    except (sqlite3.IntegrityError, psycopg.IntegrityError) as error:
        is_duplicate_response = (
            "responses.question_id" in str(error)
            if isinstance(error, sqlite3.IntegrityError)
            else getattr(error.diag, "constraint_name", None)
            == "responses_question_id_key"
        )
        if not is_duplicate_response:
            raise
        raise DuplicateResponseError("Your answer was already saved.") from error
    return response_id


def get_interview_bundle(user_id, interview_id):
    interview = get_interview(user_id, interview_id)
    if not interview:
        return None
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT q.*, r.answer_text, r.score, r.feedback, r.ideal_answer,
                      r.evaluation_data
               FROM questions q LEFT JOIN responses r ON r.question_id = q.id
               WHERE q.interview_id = ? ORDER BY q.question_number""",
            (interview_id,),
        ).fetchall()
        report_row = connection.execute(
            "SELECT report_data FROM reports WHERE interview_id = ?",
            (interview_id,),
        ).fetchone()
    return {
        "interview": interview,
        "questions": [dict(row) for row in rows],
        "report_data": report_row["report_data"] if report_row else None,
    }


def complete_interview(user_id, interview_id, report):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id FROM interviews WHERE id = ? AND user_id = ? AND status = 'Active'",
            (interview_id, user_id),
        ).fetchone()
        if not row:
            raise ValueError("This interview is not active or is unavailable.")
        connection.execute(
            """INSERT INTO reports
               (id, interview_id, overall_score, strengths, weaknesses,
                recommendations, report_data)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                str(uuid.uuid4()),
                interview_id,
                report["overall_score"],
                report["strengths_json"],
                report["weaknesses_json"],
                report["recommendations_json"],
                report["report_json"],
            ),
        )
        connection.execute(
            """UPDATE interviews SET status = 'Completed', overall_score = ?,
               completed_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?""",
            (report["overall_score"], interview_id, user_id),
        )


def list_interviews(user_id):
    with get_connection() as connection:
        rows = connection.execute(
            """SELECT id, job_role, interview_mode, overall_score, started_at,
                      completed_at, status
               FROM interviews WHERE user_id = ? ORDER BY started_at DESC""",
            (user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def dashboard_stats(user_id):
    with get_connection() as connection:
        row = connection.execute(
            """SELECT COUNT(CASE WHEN status = 'Completed' THEN 1 END) AS total,
                      MAX(CASE WHEN status = 'Completed' THEN overall_score END) AS latest_score
               FROM interviews WHERE user_id = ?""",
            (user_id,),
        ).fetchone()
    return dict(row)
