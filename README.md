# Plan2BIM AI

AI-assisted, geometry-first architectural drawing conversion platform.

> **Current Status: Milestone 1 — Foundation**
> Authentication, organization-based tenant isolation, project management, safe PDF/PNG/JPG upload with SHA-256 verification, Docker Compose environment, database migrations, and minimal Next.js workspace UI.
>
> **Important:** Plan2BIM AI does **not** promise perfect automatic conversion or produce construction-ready / structurally approved drawings without qualified professional review.

## Quick Start (Docker Compose)

1. Copy the environment template:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Start PostgreSQL (PostGIS), Redis, FastAPI backend (runs Alembic migrations automatically), and Next.js frontend:
   ```powershell
   docker compose up --build
   ```
3. Open:
   - Frontend: `http://localhost:3000`
   - FastAPI interactive docs (Swagger): `http://localhost:8000/docs`
   - Health check: `http://localhost:8000/health`

## Local Development (Without Docker for Frontend/Backend Tests)

### Backend Tests (Pytest)
```powershell
cd backend
python -m pytest -v
```

### Frontend Tests (Vitest) & Build
```powershell
cd frontend
npm install
npm test
npm run build
```

## Milestone 1 Status Matrix

| Feature | Status |
| :--- | :--- |
| FastAPI + SQLAlchemy 2.0 + Alembic + PostGIS migration | Implemented and tested |
| JWT Auth (register, login, `/me`) + automatic workspace org | Implemented and tested |
| Organization-based tenant isolation on projects & files | Implemented and tested |
| Project CRUD + pagination | Implemented and tested |
| PDF/PNG/JPG upload, magic-bytes check, SHA-256, immutable local storage | Implemented and tested |
| Next.js UI (Landing, Auth, Dashboard, Create Project, Project Detail + Upload) | Implemented and tested (build + Vitest) |
| Drawing processing, OCR, scale calibration | Planned (Milestone 2) |
| Canonical geometry engine & Shapely validation | Planned (Milestone 3) |
| 3D GLB generation & Three.js viewer | Planned (Milestone 4) |
| IfcOpenShell BIM / IFC export | Planned (Milestone 5) |
| Blender headless rendering | Planned (Milestone 6) |
| Expert review dashboard & model versioning | Planned (Milestone 7) |
| n8n workflows, Redis workers, billing adapter | Planned (Milestone 8) |
| DXF & licensed DWG conversion | Planned (Milestone 9) |

## Licence Note

`PyMuPDF` uses **AGPL-3.0**. Before launching a closed-source commercial SaaS, either obtain a commercial licence from Artifex or swap PDF inspection/rasterisation to `pypdfium2` (Apache-2.0 / BSD-3).

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
