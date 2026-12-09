# ATHLETIX — National Athlete Opportunity, Intelligence & Development Network

> *Every Talent Deserves a Chance. Every Athlete Deserves a Future.*

ATHLETIX is a full-stack sports technology, AI biomechanics, safety, parent engagement, and opportunity platform connecting **9 backend-enforced user roles**:
1. **Athlete** (`athlete`)
2. **Parent / Guardian** (`parent`)
3. **Coach** (`coach`)
4. **Sports Academy** (`academy`)
5. **Sponsor** (`sponsor`)
6. **Government Authority** (`government`)
7. **Women Athlete Safety Officer** (`safety_officer`)
8. **Verification Officer** (`verification_officer`)
9. **Platform Administrator** (`admin`)

## Technology Stack
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, React Router, Lucide Icons, Recharts
- **Backend:** Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, PBKDF2-SHA256 + JWT Auth
- **Database:** PostgreSQL 19 (`athletix_network`)
- **AI Service (`ai-service/`):** OpenCV + MediaPipe modular sport analyzer, grounded Parent Confidence Assistant, explainable Opportunity Matcher, and advisory document checksum checker

## Repository Structure
```text
athletix/
├── frontend/          # React + TypeScript + Vite + Tailwind CSS SPA
├── backend/           # FastAPI REST API, SQLAlchemy models, Alembic migrations & seed
├── ai-service/        # Modular computer vision & intelligence package
├── database/          # Database schema references
├── docs/              # SRS, Architecture, DB Design, API, Testing & Deployment guides
├── tests/             # Pytest integration, RBAC, CV & 15-workflow E2E tests
├── deployment/        # Production service & proxy configuration templates
└── scripts/           # Startup scripts
```

## Quick Start

### 1. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
copy ..\.env.example .env   # Configure DATABASE_URL and JWT_SECRET_KEY
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m app.db.seed
.\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173` in your browser and use the built-in **Fictional Demo Accounts** selector on `/login` (demo password: `DemoUser@2026`).

## Automated Tests
```powershell
cd backend
.\.venv\Scripts\pytest.exe ..\tests\test_athletix_e2e.py -v
```
