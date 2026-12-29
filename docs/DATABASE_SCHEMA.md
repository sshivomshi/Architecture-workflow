# Database Schema (Milestone 1)

Managed by **Alembic** (`backend/alembic/versions/0001_initial_m1.py`). Enables the `postgis` extension automatically on PostgreSQL.

All primary keys are UUIDs. All tables carry UTC timestamps.

## Tables Implemented in Milestone 1

| Table | Purpose | Key Columns |
| :--- | :--- | :--- |
| `users` | Registered accounts | `id`, `email` (unique), `full_name`, `hashed_password`, `is_active` |
| `organizations` | Tenant workspaces | `id`, `name`, `slug` (unique) |
| `memberships` | User-to-org RBAC | `id`, `user_id` (FK), `organization_id` (FK), `role` |
| `projects` | Architectural projects | `id`, `organization_id` (FK), `created_by_id` (FK), `name`, `building_type`, `status` |
| `files` | Uploaded drawing metadata | `id`, `project_id` (FK), `original_filename`, `mime_type`, `source_format`, `file_size_bytes`, `sha256_checksum`, `storage_key` (unique), `page_count`, `image_width`, `image_height`, `processing_status` |
| `audit_events` | Immutable security audit log | `id`, `organization_id` (FK), `user_id` (FK), `action`, `resource_type`, `resource_id`, `details_json`, `created_at` |

## Tenant Isolation Rule
Every project and file endpoint verifies that the authenticated user has a row in `memberships` for the project's `organization_id`. Direct access to another organization's resource returns `403 Forbidden`.
