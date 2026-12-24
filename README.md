# DevIntel

DevIntel analyzes multiple Git repositories, maps dependencies between components and APIs, and explains which services and teams a change may affect.

This repository currently contains **Phase 0 only**: a React frontend, a FastAPI backend, and a PostgreSQL connectivity check. Repository ingestion and later phases are not implemented.

## Layout

```text
backend/          FastAPI application and tests
frontend/         React + TypeScript + Vite application
```

The backend is a modular monolith. `app/main.py` creates the API, `app/config.py` loads settings, `app/database.py` owns the SQLAlchemy engine, and `app/api/health.py` exposes the status endpoint.

## Prerequisites

- Python 3.13
- Node.js 24
- PostgreSQL listening on `127.0.0.1:5432`

This machine already has PostgreSQL 18 running as the `postgresql-x64-18` service. Docker is not required for local development.

Create the application database once, using the password chosen when PostgreSQL was installed:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h 127.0.0.1 -d postgres -c "CREATE DATABASE devintel;"
```

## Configure

```powershell
Copy-Item backend\.env.example backend\.env
```

Edit `backend/.env` and replace `CHANGE_ME` with the `postgres` user's password. `backend/.env` is gitignored.

## Run the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API: http://127.0.0.1:8000/api/health
- Interactive docs: http://127.0.0.1:8000/docs

`GET /api/health` returns HTTP 200 when PostgreSQL accepts `SELECT 1`. It returns HTTP 503 when the API process is up but the database is not configured or cannot be reached. The API field stays `ok` in both cases. Password values are removed from error text.

## Run the frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173. Vite proxies `/api` to the backend, so the page calls `/api/health` on the same origin.

## Tests

From `backend`, with the virtual environment created:

```powershell
.\.venv\Scripts\python -m pytest
```

The automated tests cover the health response and configuration failures. They do not require a live database. A live check is the `/api/health` request after `DATABASE_URL` is set.
