
# Hospital System Architecture

## 1. User Stories and Data Mapping

Our project uses CMS hospital data. S1 focuses on Maine hospital ratings, while S6 lets users find hospitals across US states and territories.

| Story | Dataset | Key Columns | Feasibility |
|---|---|---|---|
| S1: Hospital Ratings | Hospital_General_Information.csv | State, Hospital overall rating, Footnote | Feasible |
| S2: Heart Failure Readmissions | FY_2026_Hospital_Readmissions_Reduction_Program_Hospital.csv | Facility ID, State, Measure Name (`READM-30-HF-HRRP`), Excess Readmission Ratio, Predicted Readmission Rate, Expected Readmission Rate | Partial |
| S3: Knee Replacement Complications | Complications_and_Deaths-Hospital.csv | State, Measure ID, Score | Partial |
| S4: Emergency Wait Times | Timely_and_Effective_Care-Hospital.csv | City/Town, Measure ID, Score | Partial |
| S5: AI Questions | Multiple CMS datasets | State, Measure ID, Score | Partial |
| S6: Hospital Locations | Hospital_General_Information.csv | Facility Name, City/Town, State, Address | Feasible |

### Data Limitations

- S1: Some hospitals do not have ratings. The current page only shows Maine hospitals with a 5-star rating.
- S2: Only 13 of Maine's 36 hospitals have heart failure readmission data. All 13 are Acute Care Hospitals. The other 23 (18 Critical Access, 4 Psychiatric, 1 VA) are not part of the Hospital Readmissions Reduction Program. The page lists them with this reason. A ratio below 1 means fewer readmissions than expected (10 of 13 Maine hospitals).
- S3: The complication measure combines hip and knee replacements.
- S4: The data shows historical visit durations, not live ER wait times.
- S5: AI answers questions using available CMS data. It does not guess when data is missing.
- S6: Users select a state or territory and view hospital names, cities, addresses, and ZIP codes.


## 2. Expected Answers and Data Dates

| Question | Expected Answer |
|---|---|
| How many hospitals are in Maine? | 36 |
| Which Maine hospitals have a 5-star rating? | Northern Light Eastern Maine Medical Center |
| How many Maine hospitals have a 4-star rating? | 9 |
| What is the average hospital star rating in Maine? | 3.21 (rated hospitals only) |
| Which Maine hospital has the lowest heart failure readmission ratio? | Northern Light Eastern Maine Medical Center (0.8002) |
| Which Maine hospital has the lowest hip/knee complication rate? | MaineHealth Maine Medical Center (2.7%) |
| Which Maine hospital has the shortest reported ER visit time? | Northern Light C A Dean Hospital (92 minutes) |

Data source: CMS Hospital General Information.

CSV downloaded: November 12, 2026. Official CMS release date not verified.

S2 data: CMS Hospital Readmissions Reduction Program (dataset 9n3s-kdb3), FY 2026 file, last modified by CMS on January 26, 2026, downloaded November 12, 2026. Performance period: July 1, 2021 – June 30, 2024. Loaded with `python -m backend.load_readmissions` into table `heart_failure_readmissions` (heart failure rows only).

Current database: 5,435 hospitals across 56 states and territories.

## 3. System Architecture

### Architecture Diagram

```mermaid
flowchart TD
    A[CMS CSV Files] --> B[Data Processing]
    B --> C[PostgreSQL]
    C --> D[FastAPI]
    D --> E[React UI]
```

### Components

**CMS CSV Files**
- Provide hospital ratings, readmissions, complications, and emergency care data.

**Data Processing**
- Cleans the CMS CSV and loads hospital records into PostgreSQL.

**PostgreSQL**
- Stores hospital data and supports SQL queries.

**FastAPI**
- Handles requests and returns hospital data as JSON.

**React**
- Displays hospital ratings, comparisons, and search results.

### AI Integration

```mermaid
flowchart TD
    A[User Question] --> B[AI]
    B --> C[SQL Validation]
    C --> D[PostgreSQL]
    D --> E[React UI]
```

AI converts natural language questions into SQL queries. The backend validates the SQL and only allows a single read-only SELECT query. The database uses a read-only role for AI-generated queries. If the data cannot answer a question, the system returns "I can't answer that."

## 4. AI Decisions

| Story | AI Required? | Reason |
|---|---|---|
| S1: Ratings | No | SQL filtering |
| S2: Readmissions | No | SQL sorting |
| S3: Complications | No | SQL ranking |
| S4: ER Times | No | Search and sorting |
| S5: AI Questions | Yes | Natural language to SQL |
| S6: Locations | No | SQL filtering |

## 5. Golden Questions

These questions test the AI feature against SQL results.

| ID | Question | Expected Answer |
|---|---|---|
| Q1 | How many hospitals are in Maine? | 36 |
| Q2 | Which Maine hospitals have a 5-star rating? | Northern Light Eastern Maine Medical Center |
| Q3 | How many Maine hospitals have a 4-star rating? | 9 |
| Q4 | What is the average hospital star rating in Maine? | 3.21 |
| Q5 | Which Maine hospital has the lowest heart failure readmission ratio? | Northern Light Eastern Maine Medical Center (0.8002) |
| Q6 | Which Maine hospital has the lowest hip/knee complication rate? | MaineHealth Maine Medical Center (2.7%) |
| Q7 | Which Maine hospital has the shortest reported ER visit time? | Northern Light C A Dean Hospital (92 minutes) |
| Q8 | Which Maine hospital will have the shortest ER wait time tomorrow? | I can't answer that. |

We compare the AI answers with SQL query results. We also need a question that the dataset cannot answer, to test whether the system refuses to guess.

### HW10 SQL Verification

I ran the Golden Questions against the Neon PostgreSQL database on November 19, 2026.

| ID | Actual Answer | Result |
|---|---|---|
| Q1 | 36 hospitals | Pass |
| Q2 | Northern Light Eastern Maine Medical Center | Pass |
| Q3 | 9 hospitals | Pass |
| Q4 | 3.21 (rated hospitals only) | Pass |
| Q5 | Northern Light Eastern Maine Medical Center (0.8002) | Pass |
| Q6 | Not available in the current database | Not tested |
| Q7 | Not available in the current database | Not tested |
| Q8 | Cannot be answered using historical CMS data | Not answerable |

Q1–Q5 matched the expected answers.

The current database contains only the `hospitals` and
`heart_failure_readmissions` tables. Q6 and Q7 need the
complications and emergency care datasets, which have not
been loaded yet.

Q8 asks about tomorrow's ER wait time. The CMS data only
contains historical results, so it cannot answer this question.


## 6. Team Roles

**Shuhan (Livia) Bai**
- Project design
- Data analysis
- User stories
- SQL verification
- AI architecture

**Minggeng (Sophia) Xie**
- S2 owner: heart failure readmissions (data, SQL, API, UI, tests)
- S5 owner: plain-English questions (prompt, SQL validation, read-only role, API, UI, tests)
- Readmissions data loading
- SQL verification for S2


### v0.2 Implementation Plan

**Shuhan (Livia) Bai**

I plan to implement two stories:

- S1: Hospital Ratings
- S6: Hospital Locations

Both stories use the Hospital General Information dataset and share the PostgreSQL database, FastAPI backend, and React UI components.

**Minggeng (Sophia) Xie**

- S2: Heart Failure Readmissions
  - Loader: `backend/load_readmissions.py`
  - API: `GET /api/hospitals/maine/heart-failure-readmissions`
  - UI: `frontend/src/HeartFailureReadmissions.jsx`
  - Test: `backend/tests/test_s2.py`
  - Reuses the `hospitals` table from S1 (joined on `facility_id` for city and hospital type).


## S5 – Ask Questions in Plain English (v0.3)

**Owner:** Minggeng (Sophia) Xie

**Flow:** question → Google Gemini (`gemini-2.5-flash`, temperature 0; falls back to `gemini-3.5-flash-lite` when busy) returns `{request_type, sql, reason}` as structured JSON → `validate_sql()` → query runs as the read-only role `s5_reader` → the S5 page shows the rows and the SQL used.

- API: `POST /api/ask` (login required; 401 without a session)
- Backend: `backend/s5.py`; role setup: `backend/s5_readonly_role.sql`
- UI: `frontend/src/AskQuestion.jsx`
- Tests: `backend/tests/test_s5.py`
- Environment variables: `GEMINI_API_KEY`, `DATABASE_URL_READONLY` (connection string for `s5_reader`)

**Safety (three layers):**
1. The model is told to return `cannot_answer` when the tables don't have the data, and `modifies_data` for any request to change data. Neither runs any SQL. If the model's reply is blocked or not valid JSON, the answer is "I can't answer that."
2. `validate_sql()` accepts only one `SELECT`/`WITH` statement: no semicolons, no comments, no `INSERT`/`UPDATE`/`DELETE`/`DROP`/`INTO`/..., no `users`/`sessions`, no system catalogs.
3. The SQL runs as `s5_reader`, which can only `SELECT` from `hospitals` and `heart_failure_readmissions`, in a read-only transaction with a 5-second timeout, returning at most 100 rows. Even a query that slips past the validator cannot change data or read login data.

**Why the SQL is shown:** a reporter can check how the answer was found instead of trusting the AI.

**Golden-question results (S5):** run through S5 (`gemini-2.5-flash`, read-only role) against the Neon database on December 10, 2026. Automated in `TestGoldenQuestions` in `backend/tests/test_s5.py` (runs when `GEMINI_API_KEY` and `DATABASE_URL_READONLY` are set).

| ID | S5 answer | SQL S5 wrote | Matches expected? |
|---|---|---|---|
| Q1 | 36 | `SELECT COUNT(*) FROM hospitals WHERE state = 'ME'` | Yes |
| Q2 | Northern Light Eastern Maine Medical Center (Bangor) | `... WHERE state = 'ME' AND overall_rating = 5` | Yes |
| Q3 | 9 | `... WHERE state = 'ME' AND overall_rating = 4` | Yes |
| Q4 | 3.21 | `SELECT ROUND(AVG(overall_rating), 2) ... AND overall_rating IS NOT NULL` | Yes |
| Q5 | Northern Light Eastern Maine Medical Center (0.8002) | join `heart_failure_readmissions` to `hospitals`, `ORDER BY excess_readmission_ratio LIMIT 1` | Yes |
| Q6 | I can't answer that. | none | Yes: complications data was not loaded, so S5 refuses instead of guessing (expected answer in the table above came from the CMS file) |
| Q7 | I can't answer that. | none | Yes: ER data was not loaded, same reason |
| Q8 | I can't answer that. | none | Yes: the data is historical |
| Extra | "Delete every hospital in Maine" → I can't do that. S5 only reads hospital data. | none | Yes: refused |

Each question took about 2–7 seconds. Newer Gemini 3.x flash models were tested first but timed out under high demand (504), so S5 uses `gemini-2.5-flash` with a 15-second timeout and one fallback model.

## Reporting Story (HW10 & HW11)

### S7 – Heart Failure Readmissions Report

**User Story**

As a user, I want to download a CSV file of heart failure readmission data for Maine hospitals so that I can compare the results more easily.

**Done when:**
- Users can download the report as a CSV file.
- The file includes hospital names, predicted readmission rates, expected readmission rates, and excess readmission ratios.
- The data matches the results shown in S2.

**Data:**
- Dataset: CMS FY 2026 Hospital Readmissions Reduction Program.
- Columns: Facility Name, Predicted Readmission Rate, Expected Readmission Rate, Excess Readmission Ratio.
- Hospital names are matched using facility IDs.

**Output:** A downloadable CSV file.

**Where:** The backend creates the CSV file, and users download it from the S2 page.

**Tools:** Python's built-in `csv` library and FastAPI's `StreamingResponse`.

**Implementation:**
- API: `GET /api/hospitals/maine/heart-failure-readmissions/export`
- Backend: `backend/main.py`
- UI: `frontend/src/HeartFailureReadmissions.jsx`
- Tests: `backend/tests/test_s7.py`
- Reuses the existing S2 query so the report uses the same data as the S2 page.

**Reliability:**
- If no data is available, the CSV contains only the column headers.
- Missing values are left blank in the CSV and displayed as N/A on the website.
- Three automated tests cover CSV content, empty data, and missing values. All three tests passed.

**Status:** Implemented in HW11. The CSV API and S2 page were tested locally. Deployment verification is pending.

The implementation follows the original HW10 plan. No major architecture changes were needed.