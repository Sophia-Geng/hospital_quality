# Hospital Data Analysis

## 1. Stories and Data Mapping

### Module ONE: Hospital General Quality

| Story | Dataset | Key Columns | Availability |
|---|---|---|---|
| S1: Hospital Ratings | Hospital_General_Information.csv | State, Hospital overall rating, Footnote | Fully |
| S2: Heart Failure Readmissions | FY_2026_Hospital_Readmissions_Reduction_Program_Hospital.csv | State, Predicted Readmission Rate, Expected Readmission Rate, Excess Readmission Ratio | Partly |
| S3: Knee Replacement Complications | Complications_and_Deaths-Hospital.csv | State, Measure ID, Score | Partly |

### Module TWO: Emergency Care

| Story | Dataset | Key Columns | Availability |
|---|---|---|---|
| S4: Emergency Wait Times | Timely_and_Effective_Care-Hospital.csv | City/Town, Measure ID, Score | Partly |

### Module THREE: Hospital Information

| Story | Dataset | Key Columns | Availability |
|---|---|---|---|
| S5: AI Questions | Multiple CMS datasets | State, Measure ID, Score | Partly |
| S6: Hospital Locations | Hospital_General_Information.csv | Facility Name, City/Town, State, Address | Fully |

NOTES: 

S1: Show 5-star hospitals and explain missing ratings using footnotes.

S2: Rank hospitals by readmission ratio. Not every hospital has data.

S3: Rank complication rates. The measure combines hip and knee replacements.

S4: Search by town and sort by minutes. The data shows historical visit durations, not live wait times.

S5: Use read-only SQL and test at least 5 questions against SQL answers.

S6: Show Maine hospitals by city with their names and addresses.


