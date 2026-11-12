
# Hospital System Architecture

## 1. User Stories and Data Mapping

Our project uses CMS hospital data. S1 focuses on Maine hospital ratings, while S6 lets users find hospitals across US states and territories.

| Story | Dataset | Key Columns | Feasibility |
|---|---|---|---|
| S1: Hospital Ratings | Hospital_General_Information.csv | State, Hospital overall rating, Footnote | Feasible |
| S2: Heart Failure Readmissions | FY_2026_Hospital_Readmissions_Reduction_Program_Hospital.csv | State, Predicted Readmission Rate, Expected Readmission Rate, Excess Readmission Ratio | Partial |
| S3: Knee Replacement Complications | Complications_and_Deaths-Hospital.csv | State, Measure ID, Score | Partial |
| S4: Emergency Wait Times | Timely_and_Effective_Care-Hospital.csv | City/Town, Measure ID, Score | Partial |
| S5: AI Questions | Multiple CMS datasets | State, Measure ID, Score | Partial |
| S6: Hospital Locations | Hospital_General_Information.csv | Facility Name, City/Town, State, Address | Feasible |

### Data Limitations

- S1: Some hospitals do not have ratings. The current page only shows Maine hospitals with a 5-star rating.
- S2: Not every hospital has heart failure readmission data.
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

## 6. Team Roles

**Shuhan (Livia) Bai**
- Project design
- Data analysis
- User stories
- SQL verification
- AI architecture


### v0.2 Implementation Plan

**Shuhan (Livia) Bai**

I plan to implement two stories:

- S1: Hospital Ratings
- S6: Hospital Locations

Both stories use the Hospital General Information dataset and share the PostgreSQL database, FastAPI backend, and React UI components.

