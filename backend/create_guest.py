import os
import hashlib
import secrets
from getpass import getpass
from backend.database import get_connection


def create_guest():
    if not os.getenv("DATABASE_URL"):
        raise RuntimeError("DATABASE_URL is not configured")

    username = "guest"
    password = getpass("Enter guest password: ")

    if len(password) < 12:
        raise ValueError("Password must be at least 12 characters")

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    ).hex()

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'user'
                )
            """)

            cursor.execute("""
                INSERT INTO users
                    (username, password_hash, salt, role)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (username) DO NOTHING
                RETURNING username
            """, (username, password_hash, salt, "user"))

            if cursor.fetchone() is None:
                print("Guest account already exists.")
            else:
                print("Guest account created successfully.")
                print("Username: guest")
                print("Role: user")


if __name__ == "__main__":
    create_guest()