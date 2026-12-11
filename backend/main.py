import csv
import io
import os

from fastapi import FastAPI, HTTPException, Request, Response, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from psycopg.rows import dict_row

from backend.database import get_connection
from backend import s5
from backend.auth import (
    verify_password,
    create_session,
    get_current_user,
    delete_session
)

# Docs live under /api so Vercel routes them to FastAPI (vercel.json sends
# every other path to the React app).
app = FastAPI(
    title="Hospital Quality Dashboard API",
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)


class AskRequest(BaseModel):
    question: str


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/api/login")
def login(data: LoginRequest, response: Response):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT id, username, password_hash, salt, role
                FROM users
                WHERE username = %s
            """, (data.username,))

            user = cursor.fetchone()

    if user is None or not verify_password(
        data.password, user[3], user[2]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_session(user[0])

    response.set_cookie(
        key="session",
        value=token,
        httponly=True,
        secure=bool(os.getenv("VERCEL")),
        samesite="lax",
        max_age=86400
    )

    return {
        "username": user[1],
        "role": user[4]
    }


@app.get("/api/me")
def current_user(request: Request):
    return get_current_user(request)


@app.post("/api/logout")
def logout(request: Request, response: Response):
    token = request.cookies.get("session")

    if token:
        delete_session(token)

    response.delete_cookie("session")

    return {"message": "Logged out successfully"}


@app.get("/")
def home():
    return {"message": "Hospital API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get(
    "/api/hospitals/maine/five-star",
    dependencies=[Depends(get_current_user)]
)
def get_five_star_hospitals():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT facility_name, city, state, overall_rating
                FROM hospitals
                WHERE state = 'ME' AND overall_rating = 5
                ORDER BY facility_name
            """)

            hospitals = cursor.fetchall()

            cursor.execute("""
                SELECT facility_name, city, state, rating_footnote
                FROM hospitals
                WHERE state = 'ME' AND overall_rating IS NULL
                ORDER BY facility_name
            """)

            unrated_hospitals = cursor.fetchall()

    return {
        "count": len(hospitals),
        "hospitals": hospitals,
        "unrated_count": len(unrated_hospitals),
        "unrated_hospitals": unrated_hospitals
    }


@app.get(
    "/api/hospitals/maine/heart-failure-readmissions",
    dependencies=[Depends(get_current_user)]
)
def get_heart_failure_readmissions():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT r.facility_id, r.facility_name, h.city, r.state,
                       r.excess_readmission_ratio::float AS excess_readmission_ratio,
                       r.predicted_readmission_rate::float AS predicted_readmission_rate,
                       r.expected_readmission_rate::float AS expected_readmission_rate,
                       r.number_of_discharges,
                       r.excess_readmission_ratio < 1 AS better_than_expected,
                       r.start_date, r.end_date
                FROM heart_failure_readmissions r
                LEFT JOIN hospitals h ON h.facility_id = r.facility_id
                WHERE r.state = 'ME' AND r.excess_readmission_ratio IS NOT NULL
                ORDER BY r.excess_readmission_ratio, r.facility_name
            """)

            hospitals = cursor.fetchall()

            cursor.execute("""
                SELECT h.facility_id, h.facility_name, h.city, h.hospital_type
                FROM hospitals h
                LEFT JOIN heart_failure_readmissions r
                       ON r.facility_id = h.facility_id
                WHERE h.state = 'ME' AND r.excess_readmission_ratio IS NULL
                ORDER BY h.hospital_type, h.facility_name
            """)

            not_included = cursor.fetchall()

    return {
        "count": len(hospitals),
        "better_than_expected_count": sum(
            1 for hospital in hospitals if hospital["better_than_expected"]
        ),
        "hospitals": hospitals,
        "not_included_count": len(not_included),
        "not_included_hospitals": not_included
    }


@app.get(
    "/api/hospitals/locations",
    dependencies=[Depends(get_current_user)]
)
def get_hospital_locations(state: str = "ME"):
    state = state.strip().upper()

    if len(state) != 2 or not state.isalpha():
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid two-letter state code"
        )

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT facility_id, facility_name, address,
                       city, state, zip_code
                FROM hospitals
                WHERE state = %s
                ORDER BY city, facility_name
            """, (state,))

            hospitals = cursor.fetchall()

    return {
        "state": state,
        "count": len(hospitals),
        "hospitals": hospitals
    }


@app.get(
    "/api/states",
    dependencies=[Depends(get_current_user)]
)
def get_states():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT state, COUNT(*) AS hospital_count
                FROM hospitals
                GROUP BY state
                ORDER BY state
            """)

            states = cursor.fetchall()

    return {
        "count": len(states),
        "states": states
    }


@app.get(
    "/api/hospitals/maine/heart-failure-readmissions/export",
    dependencies=[Depends(get_current_user)]
)
def export_heart_failure_readmissions():
    data = get_heart_failure_readmissions()
    hospitals = data["hospitals"]

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Facility Name",
        "Predicted Readmission Rate",
        "Expected Readmission Rate",
        "Excess Readmission Ratio"
    ])

    for hospital in hospitals:
        writer.writerow([
            hospital["facility_name"],
            hospital["predicted_readmission_rate"],
            hospital["expected_readmission_rate"],
            hospital["excess_readmission_ratio"]
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=maine_heart_failure_readmissions.csv"
        }
    )


@app.post("/api/ask", dependencies=[Depends(get_current_user)])
def ask_question(data: AskRequest):
    question = data.question.strip()

    if not question:
        raise HTTPException(status_code=400, detail="Please enter a question")
    if len(question) > 500:
        raise HTTPException(
            status_code=400,
            detail="Please keep your question under 500 characters"
        )

    try:
        return s5.answer_question(question)
    except s5.AskNotConfiguredError:
        raise HTTPException(
            status_code=503,
            detail="The question service is not set up yet"
        )
    except s5.AIServiceError:
        raise HTTPException(
            status_code=502,
            detail="The AI service is not responding. Please try again later."
        )
