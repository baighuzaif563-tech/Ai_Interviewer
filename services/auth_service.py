import hashlib
import hmac
import secrets

import database


ITERATIONS = 310_000


def hash_password(password):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password, encoded):
    try:
        algorithm, iterations, salt_hex, digest_hex = encoded.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


def register_user(name, email, password):
    if not name.strip() or not email.strip() or not password:
        raise ValueError("Name, email, and password are required.")
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        raise ValueError("Enter a valid email address.")
    if database.get_user_by_email(email):
        raise ValueError("An account with this email already exists.")
    try:
        return database.create_user(name, email, hash_password(password))
    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            raise ValueError("An account with this email already exists.") from error
        raise


def login_user(email, password):
    user = database.get_user_by_email(email)
    if not user or not verify_password(password, user["password_hash"]):
        return None
    return {"id": user["id"], "name": user["name"], "email": user["email"]}
