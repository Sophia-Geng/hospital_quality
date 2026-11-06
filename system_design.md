
# Hospital System Design

## PART ONE: System Architecture

### 1. Diagram

So the pipeline would be:

CMS CSV Files → Data Processing → PostgreSQL → FastAPI → React

### 2. Further Details

**CMS CSV Files**
- It provides hospital ratings, readmissions, complications, and ER data.

**Data Processing**
- Filter Maine hospitals and handle missing values.

**PostgreSQL**
- Store hospital data and support SQL queries.

**FastAPI**
- Handle requests and return hospital data as JSON.

**React**
- Display hospital rankings, comparisons, and search results.

### 3. AI Integration

The pipeline would be:

User Question → AI → SQL Validation → PostgreSQL → React

AI converts user questions into SQL queries. Besides, in terms of AI limits or restrictions on such topic, the backend validates queries and only allows read-only access. It rejects requests to modify data and returns "That's not a valid input" or "I do not understand" or "I can not answer that" when the data cannot answer a question.



## PART TWO: AI Decisions

| Story | AI Required? | Reason |
|---|---|---|
| S1: Ratings | No | SQL filtering |
| S2: Readmissions | No | SQL sorting |
| S3: Complications | No | SQL ranking |
| S4: ER Times | No | Search and sorting |
| S5: AI Questions | Yes | Natural language to SQL |
| S6: Locations | No | SQL filtering |


## PART THREE: Golden Questions

| Index | Question | Expected Answer |
|---|---|---|
| 1 | How many hospitals are in Maine? | 36 |
| 2 | Which Maine hospitals have a 5-star rating? | Northern Light Eastern Maine Medical Center |
| 3 | How many Maine hospitals have a 4-star rating? | 9 |
| 4 | What is the average hospital star rating in Maine? | 3.21 (rated hospitals only) |
| 5 | Which Maine hospital has the lowest heart failure readmission ratio? | Northern Light Eastern Maine Medical Center (0.8002) |
| 6 | Which Maine hospital has the lowest hip/knee complication rate? | MaineHealth Maine Medical Center (2.7%) |
| 7 | Which Maine hospital has the shortest reported ER visit time? | Northern Light C A Dean Hospital (92 minutes) |

NOTES:

The expected answers are checked using SQL queries on the CMS hospital data.


## PART FOUR: Team Roles

1. Shuhan (Livia) Bai:

    Lead project design, data analysis, user stories, SQL verification, and AI architecture.

2. Xieming (Sophia) Geng:

    Assist with data review and documentation.
