import hashlib
import hmac
import secrets

from fastapi import HTTPException, Request
from backend.database import get_connection


def verify_password(password, salt, password_hash):
    calculated_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    ).hex()

    return hmac.compare_digest(
        calculated_hash, password_hash
    )


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(user_id):
    token = secrets.token_urlsafe(32)

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO sessions
                    (token, user_id, expires_at)
                VALUES (%s, %s, NOW() + INTERVAL '1 day')
            """, (hash_token(token), user_id))

    return token


def get_current_user(request: Request):
    token = request.cookies.get("session")

    if not token:
        raise HTTPException(401, "Not logged in")

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT users.id, users.username, users.role
                FROM sessions
                JOIN users ON sessions.user_id = users.id
                WHERE sessions.token = %s
                AND sessions.expires_at > NOW()
            """, (hash_token(token),))

            user = cursor.fetchone()

    if user is None:
        raise HTTPException(401, "Invalid session")

    return {
        "id": user[0],
        "username": user[1],
        "role": user[2]
    }


def delete_session(token):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                DELETE FROM sessions WHERE token = %s
            """, (hash_token(token),))