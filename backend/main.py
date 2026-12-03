import csv
import io

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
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


@app.get("/api/hospitals/maine/heart-failure-readmissions")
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

@app.get("/api/hospitals/maine/heart-failure-readmissions/export")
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