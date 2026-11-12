from fastapi import FastAPI, HTTPException, HTTPException
from psycopg.rows import dict_row
from backend.database import get_connection

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Hospital API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/hospitals/maine/five-star")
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

    return {
        "count": len(hospitals),
        "hospitals": hospitals
    }


@app.get("/api/hospitals/locations")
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


@app.get("/api/hospitals/locations")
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


@app.get("/api/states")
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
