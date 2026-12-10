## Project Overview

This project uses CMS hospital data to help users explore hospital quality in Maine.

- **S1 – Hospital Ratings:** Find hospitals in Maine based on their overall ratings.
- **S2 – Heart Failure Readmissions:** Compare predicted and expected heart failure readmission rates.
- **S6 – Hospital Locations:** Explore hospital location information.

# Hospital Quality Dashboard

**Live Website:** https://hospital-quality-deploy-n3v5.vercel.app

**Team Repository:** https://github.com/nuwebdev/fall-2026-project-group-7

**Deployment Repository:** https://github.com/LiviaBai/hospital-quality-deploy

## Deployment Intro

The application is deployed on Vercel, with PostgreSQL hosted on Neon.

Since connecting Vercel directly to the organization repository requires organization approval (request sent days ago but no response), I use a separate deployment repository under my personal GitHub account.

The deployment repository contains code synchronized from the team's main branch. The team repository remains the main source of truth for development.

## Technology Stack

- Frontend: React
- Backend: Python, FastAPI
- Database: PostgreSQL (Neon)
- Deployment: Vercel
- Data Source: CMS hospital datasets


## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/nuwebdev/fall-2026-project-group-7.git
cd fall-2026-project-group-7
```

### 2. Create a Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
python -m pip install -r backend/requirements.txt
```

### 4. Configure the database

Set the `DATABASE_URL` environment variable to a valid PostgreSQL connection string.

For S5 (Ask a Question), also set:

- `GEMINI_API_KEY`: a Google Gemini API key (from Google AI Studio). Optional: `GEMINI_MODEL` to use one specific model (default: `gemini-2.5-flash`, then `gemini-3.5-flash-lite` if it is busy).
- `DATABASE_URL_READONLY`: a connection string for the read-only role `s5_reader`. Create the role once with `backend/s5_readonly_role.sql` (replace the password first).

Without these two, the rest of the site works and S5 shows "The question service is not set up yet".

### 5. Start the backend

```bash
python -m uvicorn backend.main:app --reload
```

The backend runs at http://127.0.0.1:8000 by default.

### 6. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```
Open the local URL displayed by Vite.

## Project Documentation

See `docs/architecture.md` for project architecture, golden questions, and reporting story.

