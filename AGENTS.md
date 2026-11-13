# Project Instructions

## Project Overview
This project is a hospital information website using CMS data.
It includes two user stories:

- S1: Show five-star hospitals in Maine and explain why some Maine hospitals do not have ratings.
- S2: Show Maine hospitals ordered best to worst on heart-failure readmissions, with better-than-expected ones marked.
- S6: Show hospital locations by state.

## Tech Stack
- Frontend: React and Vite
- Backend: Python and FastAPI
- Database: PostgreSQL
- Data sources: CMS Hospital General Information, CMS Hospital Readmissions Reduction Program (FY 2026)

## Project Structure
- `frontend/`: React application
- `backend/main.py`: API endpoints
- `backend/database.py`: PostgreSQL connection
- `backend/load_readmissions.py`: Loads S2 heart-failure readmission data (`python -m backend.load_readmissions`)
- `backend/tests/`: Backend tests
- `data/`: Original and cleaned CMS datasets
- `docs/architecture.md`: System design and story planning

## Development Guidelines
- Keep API routes in `backend/main.py`.
- Use parameterized SQL queries for user input.
- Keep database credentials in environment variables.
- Do not commit passwords, virtual environments, or node_modules.
- Update tests when changing backend behavior.
- Keep the frontend and backend consistent.

## Testing
Run backend tests with:

`python -m pytest backend/tests -v`

Build the frontend with:

`cd frontend && npm run build`
