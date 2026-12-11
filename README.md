# Hospital Quality Dashboard

**Live Website:** https://hospital-quality-deploy-n3v5.vercel.app

**API Docs:** https://hospital-quality-deploy-n3v5.vercel.app/api/docs

**Team Repository:** https://github.com/nuwebdev/fall-2026-project-group-7

**Deployment Repository:** https://github.com/Sophia-Geng/hospital_quality

## Project Overview

This project uses CMS hospital data to help users explore hospital quality in Maine.

- **S1 – Hospital Ratings:** Find hospitals in Maine based on their overall ratings.
- **S2 – Heart Failure Readmissions:** Compare predicted and expected heart failure readmission rates, and download them as a CSV report (S7).
- **S5 – Ask a Question:** Ask about hospital ratings and readmissions in plain English.
- **S6 – Hospital Locations:** Explore hospital location information.

All data pages require login.

## Deployment Intro

The application is deployed on Vercel, with PostgreSQL hosted on Neon.

Connecting Vercel directly to the team repository needs approval from the `nuwebdev` GitHub organization, which we requested but have not received. So Vercel deploys from a deployment repository, `Sophia-Geng/hospital_quality`, that holds a copy of the team's `main` branch. (Until December 10 it deployed from `LiviaBai/hospital-quality-deploy`, which stopped receiving updates.)

The team repository is the source of truth: every change goes through a reviewed PR to the team's `main`, and only then is `main` pushed to the deployment repository. The `v0.3` tag in the team repository marks the deployed code.

Environment variables on Vercel: `DATABASE_URL`, `GEMINI_API_KEY`, `DATABASE_URL_READONLY` (see "Configure the database" below).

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

