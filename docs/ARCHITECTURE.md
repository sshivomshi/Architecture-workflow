# Architecture Overview

Plan2BIM AI uses a **geometry-first, AI-assisted** modular architecture:

1. **Next.js Frontend (`frontend/`)** — TypeScript + Tailwind CSS UI communicating strictly with FastAPI over REST (`/api/v1`).
2. **FastAPI Backend (`backend/app/`)** — Handles authentication (JWT + bcrypt), organization-based authorization, project CRUD, file validation/uploads, metadata extraction, and audit events.
3. **PostgreSQL 16 + PostGIS (`db`)** — Relational and future spatial metadata store. Raw files are **never** stored inside Postgres.
4. **Private Storage Adapter (`backend/app/services/storage.py`)** — Uses `LocalStorageAdapter` in development under UUID keys outside the public web root. Designed to swap to S3-compatible storage in Milestone 8.
5. **Redis (`redis`)** — Provisioned in Docker Compose for Milestone 2+ background job queues.
6. **Processing Pipeline (`backend/processing/`)** — Scaffolded package boundary for ingestion, preprocessing, vision, OCR, calibration, reconstruction, validation, BIM, rendering, and exports (Milestones 2–6).
7. **Automation (`n8n/workflows/`)** — Reserved for Milestone 8 webhook orchestration. n8n never performs geometry calculations.

## Why Python 3.12 in Docker?
Your machine runs Python 3.14, while several computer-vision and BIM wheels (OpenCV, Shapely, PaddleOCR, IfcOpenShell) release prebuilt binaries for Python 3.12 first. Pinning `python:3.12-slim` in `backend/Dockerfile` prevents painful C++ build failures in Milestones 2–5.
