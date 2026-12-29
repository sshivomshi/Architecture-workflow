# Development Roadmap

- **Milestone 1 – Foundation (Current):** Repo structure, Docker Compose (PostGIS, Redis, Backend, Frontend), Alembic migrations, JWT auth, org RBAC, project CRUD, safe PDF/PNG/JPG upload, tests, docs.
- **Milestone 2 – Drawing Processing:** PDF rasterisation, preprocessing, OCR, dimension extraction, initial wall detection, scale calibration UI & API.
- **Milestone 3 – Geometry Engine:** Canonical Pydantic intermediate schema, wall centrelines & intersections, room boundaries, openings, Shapely validation.
- **Milestone 4 – 3D Generation:** Walls/floors/openings builder, GLB export, Three.js interactive browser viewer.
- **Milestone 5 – BIM:** IfcOpenShell project/site/building/storeys/walls/slabs/doors/windows, IFC validation report.
- **Milestone 6 – Visualisation:** Separate Blender headless rendering service with camera/material/lighting presets.
- **Milestone 7 – Expert Review:** Review dashboard, manual corrections, approval lifecycle, model version history.
- **Milestone 8 – Automation & SaaS:** n8n workflows A–D, Redis workers, billing adapter, usage ledger, notifications.
- **Milestone 9 – Expansion:** DXF (`ezdxf`), licensed DWG conversion adapter, multi-storey & improved computer vision.
