"""Load CMS heart-failure readmission data into PostgreSQL (story S2).

Source: CMS Provider Data Catalog, "Hospital Readmissions Reduction Program"
(dataset 9n3s-kdb3), file FY_2026_Hospital_Readmissions_Reduction_Program_Hospital.csv.
Only rows with Measure Name = READM-30-HF-HRRP are kept.

Usage (from the project root):
    python -m backend.load_readmissions
"""

import csv
from datetime import datetime
from pathlib import Path

from backend.database import get_connection

CSV_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "FY_2026_Hospital_Readmissions_Reduction_Program_Hospital.csv"
)
HEART_FAILURE_MEASURE = "READM-30-HF-HRRP"

CREATE_TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS heart_failure_readmissions (
        facility_id TEXT PRIMARY KEY,
        facility_name TEXT NOT NULL,
        state CHAR(2) NOT NULL,
        number_of_discharges INTEGER,
        excess_readmission_ratio NUMERIC(6, 4),
        predicted_readmission_rate NUMERIC(7, 4),
        expected_readmission_rate NUMERIC(7, 4),
        number_of_readmissions TEXT,
        footnote TEXT,
        start_date DATE,
        end_date DATE
    )
"""

INSERT_SQL = """
    INSERT INTO heart_failure_readmissions (
        facility_id, facility_name, state, number_of_discharges,
        excess_readmission_ratio, predicted_readmission_rate,
        expected_readmission_rate, number_of_readmissions,
        footnote, start_date, end_date
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


def to_number(value, cast=float):
    """CMS uses 'N/A' or blanks for missing values; store those as NULL."""
    try:
        return cast(value)
    except (TypeError, ValueError):
        return None


def to_date(value):
    try:
        return datetime.strptime(value, "%m/%d/%Y").date()
    except (TypeError, ValueError):
        return None


def read_heart_failure_rows(csv_path=CSV_PATH):
    with open(csv_path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            if row["Measure Name"] != HEART_FAILURE_MEASURE:
                continue

            yield (
                row["Facility ID"],
                row["Facility Name"],
                row["State"],
                to_number(row["Number of Discharges"], int),
                to_number(row["Excess Readmission Ratio"]),
                to_number(row["Predicted Readmission Rate"]),
                to_number(row["Expected Readmission Rate"]),
                row["Number of Readmissions"] or None,
                row["Footnote"] or None,
                to_date(row["Start Date"]),
                to_date(row["End Date"]),
            )


def load():
    rows = list(read_heart_failure_rows())

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(CREATE_TABLE_SQL)
            cursor.execute("TRUNCATE heart_failure_readmissions")
            cursor.executemany(INSERT_SQL, rows)

    print(f"Loaded {len(rows)} heart-failure rows into heart_failure_readmissions")


if __name__ == "__main__":
    load()
