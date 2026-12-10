"""S5: answer plain-English questions about Maine hospital data.

Flow: question -> Gemini writes one SELECT -> validate_sql() checks it ->
run_readonly_query() runs it as the read-only database role.
"""
import json
import os
import re

import psycopg
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

# Tried in order: if one is overloaded (503) or rate-limited (429), use the next.
MODELS = (
    [os.getenv("GEMINI_MODEL")] if os.getenv("GEMINI_MODEL")
    else ["gemini-2.5-flash", "gemini-3.5-flash-lite"]
)
MAX_ROWS = 100
CANT_ANSWER = "I can't answer that."
WONT_CHANGE_DATA = (
    "I can't do that. S5 only reads hospital data; it never changes it."
)

SYSTEM_PROMPT = """You turn a reporter's question about hospital quality into one \
PostgreSQL SELECT query. You can only use these two tables:

hospitals -- CMS Hospital General Information (one row per hospital, all US states)
  facility_id TEXT (CMS certification number, e.g. '200037')
  facility_name TEXT (upper case, e.g. 'NORTHERN LIGHT EASTERN MAINE MEDICAL CENTER')
  address TEXT, city TEXT (upper case), state CHAR(2) (e.g. 'ME'), zip_code TEXT,
  county TEXT, hospital_type TEXT (e.g. 'Acute Care Hospitals',
  'Critical Access Hospitals', 'Psychiatric', 'Acute Care - Veterans Administration')
  overall_rating INTEGER (1-5 stars, NULL when the hospital has no rating)
  rating_footnote TEXT (CMS footnote explaining a missing rating)

heart_failure_readmissions -- CMS Hospital Readmissions Reduction Program, FY 2026,
heart failure only (performance period July 1, 2021 - June 30, 2024)
  facility_id TEXT (joins to hospitals.facility_id), facility_name TEXT, state CHAR(2)
  number_of_discharges INTEGER
  excess_readmission_ratio NUMERIC (below 1 = fewer readmissions than expected; NULL if not reported)
  predicted_readmission_rate NUMERIC (percent), expected_readmission_rate NUMERIC (percent)
  start_date DATE, end_date DATE

Rules:
- If the question can be answered from these columns, set request_type to
  "answerable" and write exactly one read-only SELECT (or WITH ... SELECT) query.
  No semicolons, no comments. Only use the two tables above.
- Averages of overall_rating should ignore NULL ratings. When finding the lowest
  or highest value, exclude NULLs. Round averages to 2 decimal places.
- Return readable columns (facility_name, city, and the values asked about).
- If the question needs data these tables do not have (for example complications,
  emergency room times, inspections, costs, live or future data, or anything
  about users or logins), set request_type to "cannot_answer" and sql to "".
  Never guess.
- If the request asks to add, change or delete data or the database structure,
  set request_type to "modifies_data" and sql to "".
- reason: one short sentence explaining your decision."""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "request_type": {
            "type": "string",
            "enum": ["answerable", "cannot_answer", "modifies_data"],
        },
        "sql": {"type": "string"},
        "reason": {"type": "string"},
    },
    "required": ["request_type", "sql", "reason"],
    "additionalProperties": False,
}

FORBIDDEN_WORDS = {
    "insert", "update", "delete", "merge", "drop", "alter", "create",
    "truncate", "grant", "revoke", "copy", "call", "do", "execute",
    "prepare", "vacuum", "lock", "set", "reset", "into", "comment",
    "refresh", "listen", "notify", "users", "sessions",
}


class UnsafeQueryError(ValueError):
    """The generated SQL is not a single read-only SELECT."""


class AskNotConfiguredError(RuntimeError):
    """S5 needs GEMINI_API_KEY and DATABASE_URL_READONLY."""


# Errors from the AI service (bad key, quota, outage).
AIServiceError = genai_errors.APIError


def validate_sql(sql):
    """Return the cleaned SQL if it is one read-only SELECT, else raise."""
    cleaned = sql.strip().rstrip(";").strip()

    if not cleaned:
        raise UnsafeQueryError("Empty query")
    if ";" in cleaned:
        raise UnsafeQueryError("Only one statement is allowed")
    if "--" in cleaned or "/*" in cleaned:
        raise UnsafeQueryError("Comments are not allowed")

    words = re.findall(r"[a-z_]+", cleaned.lower())
    if words[0] not in ("select", "with"):
        raise UnsafeQueryError("Only SELECT queries are allowed")

    blocked = FORBIDDEN_WORDS.intersection(words)
    if blocked:
        raise UnsafeQueryError(
            f"Query uses a blocked keyword: {sorted(blocked)[0]}"
        )
    if any(word.startswith("pg_") or word == "information_schema" for word in words):
        raise UnsafeQueryError("System tables and functions are not allowed")

    # Which tables it may read is enforced by the read-only role's grants.
    return cleaned


def generate_sql(question, client=None):
    """Ask Gemini for a plan: {request_type, sql, reason}."""
    if client is None:
        if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
            raise AskNotConfiguredError("GEMINI_API_KEY is not set")
        client = genai.Client(http_options=types.HttpOptions(
            timeout=15_000,  # milliseconds; keep the page from hanging
            retry_options=types.HttpRetryOptions(attempts=1),
        ))

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        response_mime_type="application/json",
        response_json_schema=OUTPUT_SCHEMA,
        temperature=0,
    )

    for index, model in enumerate(MODELS):
        try:
            response = client.models.generate_content(
                model=model, contents=question, config=config
            )
            break
        except genai_errors.APIError as error:
            busy = error.code in (429, 500, 503, 504)
            if not busy or index == len(MODELS) - 1:
                raise

    try:
        plan = json.loads(response.text or "")
    except json.JSONDecodeError:
        plan = None

    if not isinstance(plan, dict) or plan.get("request_type") not in (
        "answerable", "cannot_answer", "modifies_data"
    ):
        # blocked by safety filters, cut off, or not valid JSON -> do not guess
        return {
            "request_type": "cannot_answer",
            "sql": "",
            "reason": "The AI did not return a usable answer",
        }

    return plan


def get_readonly_connection():
    url = os.getenv("DATABASE_URL_READONLY")
    if not url:
        raise AskNotConfiguredError("DATABASE_URL_READONLY is not set")
    return psycopg.connect(url)


def run_readonly_query(sql):
    with get_readonly_connection() as conn:
        conn.read_only = True
        with conn.cursor() as cursor:
            cursor.execute("SET LOCAL statement_timeout = '5s'")
            cursor.execute(sql)
            columns = [column.name for column in cursor.description]
            rows = cursor.fetchmany(MAX_ROWS + 1)

    truncated = len(rows) > MAX_ROWS
    rows = [
        [value if isinstance(value, (int, float, str, type(None))) else str(value)
         for value in row]
        for row in rows[:MAX_ROWS]
    ]
    return columns, rows, truncated


def answer_question(question, client=None):
    plan = generate_sql(question, client)
    request_type = plan.get("request_type")

    if request_type == "modifies_data":
        return {"answered": False, "message": WONT_CHANGE_DATA,
                "reason": plan.get("reason", "")}

    if request_type != "answerable":
        return {"answered": False, "message": CANT_ANSWER,
                "reason": plan.get("reason", "")}

    try:
        sql = validate_sql(plan.get("sql", ""))
    except UnsafeQueryError as error:
        return {"answered": False, "message": CANT_ANSWER,
                "reason": f"The generated query was blocked: {error}"}

    try:
        columns, rows, truncated = run_readonly_query(sql)
    except (psycopg.errors.ProgrammingError, psycopg.errors.DataError,
            psycopg.errors.QueryCanceled) as error:
        # bad column, permission denied for the read-only role, timeout, ...
        return {"answered": False, "message": CANT_ANSWER,
                "reason": f"The query could not run: {type(error).__name__}"}

    if not rows:
        return {"answered": True, "message": "No matching data was found.",
                "sql": sql, "columns": columns, "rows": [],
                "truncated": False, "reason": plan.get("reason", "")}

    return {"answered": True, "message": "", "sql": sql, "columns": columns,
            "rows": rows, "truncated": truncated,
            "reason": plan.get("reason", "")}
