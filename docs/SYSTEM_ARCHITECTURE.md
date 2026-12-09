# System Architecture — ATHLETIX

## 1. High-Level Architecture

ATHLETIX follows a modular three-tier architecture with a dedicated AI computer vision processing package, a FastAPI REST backend with strict RBAC and consent enforcement, a normalized PostgreSQL 19 database, and a React + TypeScript + Vite + Tailwind CSS single-page application.

```mermaid
flowchart TB
    subgraph Client["Frontend (React + TypeScript + Vite + Tailwind CSS)"]
        LP["Public Landing & QR Passport View"]
        AUTH["Auth & Role Router"]
        DASH["9 Role-Specific Dashboards"]
    end

    subgraph API["Backend API (FastAPI + Pydantic + SQLAlchemy)"]
        GW["JWT Auth & RBAC Middleware"]
        MOD_ATH["Athletes & Digital Passports"]
        MOD_COACH["Coaches, Academies & Facility Slots"]
        MOD_PARENT["Parent Connect & Balance Planner"]
        MOD_OPP["Scholarships, Competitions & Sponsors"]
        MOD_SAFE["Women Athlete Safety (Isolated Access)"]
        MOD_GOV["Government Analytics & Gap Map"]
        MOD_VER["Verification & Audit Engine"]
        MOD_EXCH["Resource Exchange, Wellness & Careers"]
    end

    subgraph AI["AI Service (ai-service/)"]
        CV["OpenCV + MediaPipe Pose Analyzer"]
        DUP["Document Checksum / Suspicion Flagging"]
        PARENT_AI["Grounded Parent Confidence Assistant"]
        MATCH["Opportunity Matching Engine"]
    end

    subgraph Data["Storage Layer"]
        PG[("PostgreSQL 19\nNormalized Schema")]
        FS["Secure Local File Storage\n(uploads/)"]
    end

    Client -->|HTTPS / REST JSON + Bearer JWT| GW
    GW --> MOD_ATH & MOD_COACH & MOD_PARENT & MOD_OPP & MOD_SAFE & MOD_GOV & MOD_VER & MOD_EXCH
    MOD_ATH --> CV
    MOD_VER --> DUP
    MOD_PARENT --> PARENT_AI
    MOD_OPP --> MATCH
    API --> PG
    API --> FS
    CV --> FS
```

## 2. Security & Privacy Boundaries

```mermaid
flowchart LR
    REQ["Incoming Request + JWT"] --> AUTH["Verify JWT Signature & Session"]
    AUTH --> STATUS["Check User Status == active"]
    STATUS --> RBAC["Role Guard (require_roles)"]
    RBAC --> SCOPE["Ownership / Consent / Jurisdiction Check"]
    SCOPE -->|Safety Reports| SAFE_ONLY["Only Reporter & Safety Officer"]
    SCOPE -->|Wellness Logs| ATH_ONLY["Only Athlete Owner"]
    SCOPE -->|Parent View| CONSENT["Requires Minor Guardian Link or Adult Consent"]
    SCOPE -->|Gov Analytics| JURIS["Scoped to Assigned State/District, Aggregated Only"]
```

### Key Architectural Decisions
1. **Single Coherent Authentication**: FastAPI issues signed HS256 JWT tokens backed by a `user_sessions` table and PBKDF2-SHA256 password hashing (via `passlib`/`hashlib`—zero dependency fragility on Python 3.13).
2. **Confidential Isolation**: `safety_incidents`, `journey_sessions`, and `wellness_records` are strictly isolated at the API dependency and query level. Government users only receive aggregated statistical views—never PII or safety records.
3. **Modular AI Computer Vision**: `ai-service/` exposes a clean Python package imported by the FastAPI service (and runnable standalone). It uses a `SportAnalyzer` registry (`sprint_stride`, `squat_jump`), running OpenCV + MediaPipe Pose when available and transparently degrading to optical-flow/frame-kinematic baseline analysis with explicit limitation disclosure if MediaPipe weights cannot be downloaded offline.
4. **Local Secure File Storage**: Uploaded certificates, videos, and evidence documents are stored with UUID filenames outside web-static execution paths, validated by extension and size, and indexed in PostgreSQL `documents`.

## 3. Repository Layout
```text
athletix/
├── frontend/          # React 18+ / TypeScript / Vite / Tailwind CSS / Lucide / Recharts
├── backend/           # FastAPI app, SQLAlchemy models, routers, services, Alembic migrations
├── ai-service/        # Modular OpenCV/MediaPipe video analyzer, matcher, parent assistant
├── database/          # SQL init/seed helpers & schema references
├── docs/              # SRS, Architecture, Database, API, Testing, Deployment docs
├── tests/             # Pytest unit, integration, RBAC & E2E workflow tests
├── deployment/        # Production env templates, Nginx/systemd/Procfile examples
└── scripts/           # One-command dev startup, DB setup & seed scripts
```
