# Plan2BIM AI

> **Geometry-first, AI-assisted architectural drawing conversion platform.**  
> Upload 2D architectural drawings and evolve them into measurable, editable 3D and BIM starting models with transparent verification status and traceable expert review.

![Status: Milestone 1 Foundation](https://img.shields.io/badge/status-Milestone%201%20Foundation-2563eb)
![Backend: FastAPI + Python 3.12](https://img.shields.io/badge/backend-FastAPI%20%7C%20Python%203.12-009688)
![Frontend: Next.js 15 + TypeScript](https://img.shields.io/badge/frontend-Next.js%2015%20%7C%20TypeScript-18181b)
![Database: PostgreSQL 16 + PostGIS](https://img.shields.io/badge/database-PostgreSQL%2016%20%7C%20PostGIS-336791)
![Tests: 7 Pytest + 3 Vitest Passing](https://img.shields.io/badge/tests-7%20Pytest%20%2B%203%20Vitest-16a34a)

> **Important Accuracy & Safety Disclaimer**  
> Plan2BIM AI does **not** promise perfect automatic conversion, does **not** invent missing dimensions, and does **not** produce construction-ready or structurally approved drawings. All generated geometry must undergo qualified professional review before any construction or structural use.

---

## Product Mindmap

Every branch below is accurately labeled with its current milestone status: **`M1` = Implemented & verified** · **`M2–M9` = Planned (not built yet)**.

```mermaid
mindmap
  root((Plan2BIM AI))
    Frontend Next.js 15
      Live Pages M1
        Landing /
        Login /login
        Register /register
        Dashboard /dashboard
        Create Project /projects/new
        Project & Upload /projects/id
      Planned Workspaces
        Scale Calibration M2
        2D Konva Editor M3
        3D Three.js Viewer M4
        Quality Dashboard M3
        Expert Review M7
        Export Centre M4-M5
    Backend FastAPI
      Auth & RBAC M1
        Register + Auto Org
        Login + bcrypt
        JWT Bearer Auth
        Org Membership Guard
        Write Role Enforcement
      Projects API M1
        Create / Read / Update
        Paginated List
        Delete + File Cleanup
      File Upload API M1
        PDF / PNG / JPG Only
        1 MB Chunked Size Cap
        Magic-Byte Validation
        SHA-256 Checksum
        PyMuPDF & Pillow Meta
        Authorized Attachment DL
      Security & Audit M1
        Prod Secret Guard
        Security Headers
        Restricted CORS
        Audit Events Table
    Data & Infrastructure
      PostgreSQL 16 + PostGIS M1
        users / organizations
        memberships / projects
        files / audit_events
        Alembic 0001_initial_m1
      Private Storage M1
        StorageAdapter Interface
        LocalStorageAdapter UUID Keys
        S3 Adapter Planned M8
      Redis 7 M1 Provisioned
        Queue & Workers Planned M2+
      Docker Compose M1
        Multi-stage Next.js Standalone
        Python 3.12 Backend
    Planned Pipeline M2-M9
      Drawing Processing M2
        Vector vs Raster Branch
        Preprocessing & OCR
        Dimension Extraction
        Scale Calibration
      Geometry Engine M3
        Canonical Pydantic IR
        Walls / Rooms / Openings
        Shapely Validation
      3D & BIM M4-M5
        GLB Export
        IfcOpenShell IFC4
        Automated Validation
      Visualisation M6
        Blender Headless Service
        Cameras / Lighting / Materials
      Review & SaaS M7-M8
        Versioned Approvals
        n8n Webhooks Only
        Billing Adapter & Quotas
      Expansion M9
        DXF via ezdxf
        Licensed DWG Converter
        Multi-Storey Models
```

---

## Current Architecture

Solid arrows represent **live Milestone 1** connections. Dashed arrows represent **planned Milestones 2–8**.

```mermaid
flowchart LR
  subgraph Client["Frontend (Next.js 15 + TS + Tailwind)"]
    UI["Milestone 1 Pages"]
    FutureUI["2D Editor / 3D Viewer (M3-M4)"]
  end

  subgraph API["Backend (FastAPI, Python 3.12)"]
    REST["REST /api/v1"]
    Auth["JWT + Org RBAC"]
    Val["File Validation (Magic Bytes + SHA-256)"]
    Store["LocalStorageAdapter (UUID Keys)"]
  end

  subgraph Data["Data Layer (Docker)"]
    PG["PostgreSQL 16 + PostGIS"]
    Redis["Redis 7 (Provisioned)"]
    Vol["Private Storage Volume"]
  end

  subgraph Future["Planned Services (M2-M8)"]
    Worker["Python Workers (CV / OCR / Geometry / IFC)"]
    Blender["Blender Render Service (M6)"]
    N8N["n8n External Orchestration (M8)"]
  end

  UI --> REST
  FutureUI -.-> REST
  REST --> Auth
  REST --> Val
  REST --> PG
  Val --> Store
  Store --> Vol
  REST -.-> Redis
  Redis -.-> Worker
  Worker -.-> Vol
  Worker -.-> PG
  Worker -.-> Blender
  N8N -.-> REST
```

---

## Implemented vs Planned Status

| Area | Feature | Status |
| :--- | :--- | :--- |
| **Auth** | Register (auto-creates personal org + `owner`), login, `/api/v1/auth/me`, bcrypt, JWT | Implemented & tested |
| **Authorization** | Org membership check on every project/file route; write roles (`owner`, `admin`, `member`) enforced | Implemented & tested |
| **Database** | `users`, `organizations`, `memberships`, `projects`, `files`, `audit_events` + Alembic `0001_initial_m1` | Implemented & tested on PostgreSQL 16 + PostGIS |
| **Projects** | Create, paginated list, detail with files, update, delete (also deletes stored files) | Implemented & tested |
| **Uploads** | PDF, PNG, JPG/JPEG with chunked size cap, extension/MIME/magic-byte check, SHA-256, PyMuPDF page count, Pillow dimensions, decompression-bomb guard | Implemented & tested |
| **Security** | Prod secret fail-fast check, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, explicit CORS methods/headers, `attachment` downloads, failed-login audit events | Implemented & tested |
| **Frontend** | Landing, Login, Register, Dashboard, Create Project, Project Detail + drag-and-drop upload with progress bar | Implemented & build verified |
| **Hardening Backlog** | `HttpOnly` cookie auth, Redis rate limiting, `PyMuPDF` → `pypdfium2`, pinned Python lockfile, non-root Docker user, Postgres CI tests, dashboard summary endpoint (>50 projects) | Planned (open audit items) |
| **Core Product** | Drawing processing, OCR, scale calibration, canonical IR, 2D editor, 3D GLB/Three.js, IfcOpenShell IFC4, Blender rendering, expert review, n8n workflows, S3, billing, DXF/DWG | Planned (Milestones 2–9) |

---

## Quick Start (Docker Compose)

> **Prerequisites:** Docker Desktop (with Docker Compose v2+), Git.

1. **Clone the repository and create your local `.env`:**
   ```powershell
   git clone https://github.com/sshivomshi/Architecture-workflow.git
   cd Architecture-workflow
   Copy-Item .env.example .env
   ```
   *(If port `3000` is already in use on your machine, set `FRONTEND_PORT=3001` in `.env`.)*

2. **Build and start all services (`db`, `redis`, `backend`, `frontend`):**
   ```powershell
   docker compose up --build -d
   ```
   The backend container automatically runs `alembic upgrade head` against PostgreSQL before starting Uvicorn.

3. **Open the application:**
   - **Frontend:** `http://localhost:3000` (or `http://localhost:3001` if `FRONTEND_PORT=3001`)
   - **FastAPI Swagger Docs:** `http://localhost:8000/docs`
   - **Health Check:** `http://localhost:8000/health`

4. **Stop the stack:**
   ```powershell
   docker compose down
   ```

> **Windows note:** Your host may have Python 3.14 while `backend/Dockerfile` intentionally pins **Python 3.12** for wheel compatibility with upcoming computer-vision and BIM libraries (`opencv-python`, `shapely`, `ifcopenshell`).

---

## Running Tests

### Backend (Pytest inside Docker)
```powershell
docker compose exec -T backend python -m pytest -v
```
Latest verified result: **`7 passed` (`4.47s`, Python 3.12.16)** — covers health checks, auth, cross-tenant project & file isolation, PDF/PNG/JPG upload & SHA-256 completion, delete-cleans-storage, spoofed/corrupt/empty file rejection, and security headers. *(Uses isolated SQLite in unit tests; live PostgreSQL 16 + PostGIS was verified separately via Alembic migration + E2E smoke test.)*

### Frontend (Vitest & Production Build)
```powershell
cd frontend
npm install
npm test
npm run build
```
Latest verified result: **`3 passed` (Vitest)** and clean **Next.js `15.5.31`** standalone production build across all routes.

---

## Live API Endpoints (Milestone 1)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` & `/api/v1/health` | Public | Liveness & PostgreSQL connectivity check |
| `POST` | `/api/v1/auth/register` | Public | Create user, personal organization, and `owner` membership |
| `POST` | `/api/v1/auth/login` | Public | Verify credentials, issue JWT, log success/failure audit event |
| `GET` | `/api/v1/auth/me` | Bearer | Current user profile and organization memberships |
| `POST` | `/api/v1/projects` | Bearer | Create a tenant-scoped project |
| `GET` | `/api/v1/projects` | Bearer | Paginated list of projects in the user's organizations |
| `GET` | `/api/v1/projects/{project_id}` | Bearer | Project details and uploaded file metadata |
| `PATCH` | `/api/v1/projects/{project_id}` | Bearer | Update project metadata (`owner`/`admin`/`member`) |
| `DELETE` | `/api/v1/projects/{project_id}` | Bearer | Delete project and remove its stored files |
| `POST` | `/api/v1/projects/{project_id}/files` | Bearer | Multipart upload (PDF/PNG/JPG, chunked cap, magic bytes, SHA-256) |
| `GET` | `/api/v1/projects/{project_id}/files` | Bearer | List files attached to a project |
| `POST` | `/api/v1/files/{file_id}/complete` | Bearer | Re-verify stored file SHA-256 integrity and finalize upload |
| `GET` | `/api/v1/files/{file_id}/download` | Bearer | Authorized original file download (`Content-Disposition: attachment`) |

---

## Repository Structure

```text
Architecture-workflow/
├── backend/
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/0001_initial_m1.py   # Initial PostgreSQL + PostGIS migration
│   ├── app/
│   │   ├── api/v1/                       # auth, projects, files, health, router
│   │   ├── auth/                         # bcrypt, JWT, membership/role guards
│   │   ├── config/                       # Pydantic Settings + prod secret guard
│   │   ├── database/                     # SQLAlchemy 2.0 engine & session
│   │   ├── models/                       # ORM models (UUID PKs, timestamps)
│   │   ├── schemas/                      # Pydantic v2 API contracts
│   │   ├── services/                     # StorageAdapter, file validation, audit
│   │   └── main.py                       # FastAPI app, CORS, security headers
│   ├── processing/                       # Scaffolded package boundary (M2–M6)
│   ├── workers/                          # Scaffolded worker boundary (M2+)
│   ├── tests/                            # Pytest suite (7 tests)
│   ├── Dockerfile                        # Python 3.12-slim
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                          # /, /login, /register, /dashboard, /projects/*
│   │   ├── components/                   # AuthProvider, AppShell
│   │   ├── lib/                          # API client, file validation helpers
│   │   └── __tests__/                    # Vitest suite (3 tests)
│   ├── Dockerfile                        # Multi-stage Next.js standalone build
│   ├── next.config.mjs
│   └── package.json
├── n8n/workflows/README.md               # Reserved for Milestone 8 workflows
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   └── ROADMAP.md
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## Important Security & Licensing Notes

- **`PyMuPDF` (AGPL-3.0):** Used in Milestone 1 for PDF page counting. Before launching a closed-source commercial SaaS, either acquire a commercial licence from Artifex or swap to `pypdfium2` (Apache-2.0/BSD-3).
- **Auth Token Storage:** Currently uses `localStorage` in Milestone 1 development. Migrating to `HttpOnly; Secure; SameSite=Lax` cookies with CSRF protection is tracked as a high-priority pre-production hardening item.
- **DWG Files:** Proprietary format — no DIY parser will be built. Support in Milestone 9 will use a documented, licensed conversion integration.
- **Secrets:** Never commit `.env` or real API keys. `.env.example` contains placeholders only.

---

## Documentation

- [Architecture Overview](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [Development Roadmap (Milestones 1–9)](docs/ROADMAP.md)
