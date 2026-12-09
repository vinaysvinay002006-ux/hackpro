# Deployment Guide — ATHLETIX

## 1. Prerequisites
- Python 3.11+ (verified on Python 3.13.12)
- Node.js 20+ & npm (verified on Node v25.2.1)
- PostgreSQL 15+ (verified on PostgreSQL 19.0)

## 2. Environment Configuration
Copy `.env.example` to `.env` inside `backend/` (and `frontend/` if overriding API URL) and configure:
- `DATABASE_URL=postgresql+psycopg://postgres:<password>@127.0.0.1:5432/athletix`
- `JWT_SECRET_KEY=<generate-strong-random-hex-secret>`
- `UPLOAD_DIR=./uploads`
- `CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173`

## 3. Database Setup & Migrations
```powershell
psql -h 127.0.0.1 -p 5432 -U postgres -c "CREATE DATABASE athletix;"
cd backend
alembic upgrade head
python -m app.seed
```

## 4. Running Locally
**Backend:**
```powershell
cd backend
.\.venv\Scripts\uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
**Frontend:**
```powershell
cd frontend
npm install
npm run dev
```

## 5. Production Notes
- Build frontend static assets via `npm run build` (`frontend/dist`) and serve behind Nginx or FastAPI static mount with HTTPS termination.
- Run FastAPI with `uvicorn` / `gunicorn` workers (`deployment/athletix-backend.service`).
- Store uploaded documents and videos on persistent encrypted storage with backups.
- Never commit `.env` files or default demo secrets in production.
