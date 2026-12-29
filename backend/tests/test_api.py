"""Backend tests for health, auth, tenant isolation, projects, and file uploads."""

import io
import uuid

from fastapi.testclient import TestClient
from PIL import Image

from tests.conftest import auth_headers, register_user

try:
    import fitz
except ImportError:
    fitz = None


def _make_png_bytes(width: int = 120, height: int = 80) -> bytes:
    img = Image.new("RGB", (width, height), color=(240, 240, 240))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_jpg_bytes(width: int = 100, height: int = 60) -> bytes:
    img = Image.new("RGB", (width, height), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _make_pdf_bytes(pages: int = 2) -> bytes:
    if fitz is not None:
        doc = fitz.open()
        for _ in range(pages):
            doc.new_page(width=595, height=842)
        data = doc.tobytes()
        doc.close()
        return data
    # Minimal valid 1-page PDF fallback if PyMuPDF is absent
    return b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"


def test_health_endpoints(client: TestClient) -> None:
    r1 = client.get("/health")
    r2 = client.get("/api/v1/health")
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json()["status"] == "ok"
    assert r1.json()["database"] == "ok"


def test_register_login_and_me(client: TestClient) -> None:
    data = register_user(client)
    assert "access_token" in data
    assert data["user"]["email"] == "architect@example.com"
    assert len(data["user"]["organizations"]) == 1
    assert data["user"]["organizations"][0]["role"] == "owner"

    # Duplicate email rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "email": "architect@example.com",
            "password": "AnotherPassword1!",
            "full_name": "Duplicate",
        },
    )
    assert dup.status_code == 409

    # Wrong password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "architect@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    # Valid login + /me
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "architect@example.com", "password": "StrongPass123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    me = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert me.status_code == 200
    assert me.json()["email"] == "architect@example.com"

    # Missing token rejected
    unauth = client.get("/api/v1/auth/me")
    assert unauth.status_code == 401


def test_project_crud_and_tenant_isolation(client: TestClient) -> None:
    user_a = register_user(client, email="a@example.com", full_name="User A")
    user_b = register_user(client, email="b@example.com", full_name="User B")

    create_resp = client.post(
        "/api/v1/projects",
        headers=auth_headers(user_a["access_token"]),
        json={
            "name": "Riverside House",
            "description": "Two-storey residential floor plan",
            "building_type": "residential",
        },
    )
    assert create_resp.status_code == 201
    project_id = create_resp.json()["id"]

    # User A sees project
    list_a = client.get("/api/v1/projects", headers=auth_headers(user_a["access_token"]))
    assert list_a.status_code == 200
    assert list_a.json()["total"] == 1

    # User B sees 0 projects and gets 403 on direct access
    list_b = client.get("/api/v1/projects", headers=auth_headers(user_b["access_token"]))
    assert list_b.status_code == 200
    assert list_b.json()["total"] == 0

    forbidden = client.get(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers(user_b["access_token"]),
    )
    assert forbidden.status_code == 403

    # Update project
    patch = client.patch(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers(user_a["access_token"]),
        json={"name": "Riverside House Rev 2"},
    )
    assert patch.status_code == 200
    assert patch.json()["name"] == "Riverside House Rev 2"

    # Unknown UUID returns 404
    missing = client.get(
        f"/api/v1/projects/{uuid.uuid4()}",
        headers=auth_headers(user_a["access_token"]),
    )
    assert missing.status_code == 404

    # Delete project
    deleted = client.delete(
        f"/api/v1/projects/{project_id}",
        headers=auth_headers(user_a["access_token"]),
    )
    assert deleted.status_code == 204


def test_file_upload_pdf_png_jpg_and_complete(client: TestClient) -> None:
    user = register_user(client)
    headers = auth_headers(user["access_token"])

    proj = client.post(
        "/api/v1/projects",
        headers=headers,
        json={"name": "Upload Test Project", "building_type": "office"},
    ).json()
    project_id = proj["id"]

    # PNG upload
    png_bytes = _make_png_bytes(120, 80)
    up_png = client.post(
        f"/api/v1/projects/{project_id}/files",
        headers=headers,
        files={"upload": ("ground_floor.png", png_bytes, "image/png")},
    )
    assert up_png.status_code == 201, up_png.text
    png_meta = up_png.json()
    assert png_meta["source_format"] == "png"
    assert png_meta["image_width"] == 120
    assert png_meta["image_height"] == 80
    assert len(png_meta["sha256_checksum"]) == 64

    # Complete & verify checksum
    comp = client.post(f"/api/v1/files/{png_meta['id']}/complete", headers=headers)
    assert comp.status_code == 200
    assert comp.json()["verified"] is True
    assert comp.json()["file"]["processing_status"] == "completed"

    # Download authorized
    dl = client.get(f"/api/v1/files/{png_meta['id']}/download", headers=headers)
    assert dl.status_code == 200
    assert dl.content == png_bytes

    # JPG upload
    jpg_bytes = _make_jpg_bytes(100, 60)
    up_jpg = client.post(
        f"/api/v1/projects/{project_id}/files",
        headers=headers,
        files={"upload": ("elevation.jpg", jpg_bytes, "image/jpeg")},
    )
    assert up_jpg.status_code == 201
    assert up_jpg.json()["source_format"] == "jpg"

    # PDF upload
    pdf_bytes = _make_pdf_bytes(pages=2)
    up_pdf = client.post(
        f"/api/v1/projects/{project_id}/files",
        headers=headers,
        files={"upload": ("plan_set.pdf", pdf_bytes, "application/pdf")},
    )
    assert up_pdf.status_code == 201
    if fitz is not None:
        assert up_pdf.json()["page_count"] == 2

    # List files returns 3
    files_list = client.get(f"/api/v1/projects/{project_id}/files", headers=headers)
    assert files_list.status_code == 200
    assert len(files_list.json()) == 3

    # Deleting the project removes stored files from disk as well
    del_resp = client.delete(f"/api/v1/projects/{project_id}", headers=headers)
    assert del_resp.status_code == 204
    dl_after = client.get(f"/api/v1/files/{png_meta['id']}/download", headers=headers)
    assert dl_after.status_code == 404


def test_file_upload_rejects_spoofed_and_unsupported_files(client: TestClient) -> None:
    user = register_user(client)
    headers = auth_headers(user["access_token"])
    proj = client.post(
        "/api/v1/projects",
        headers=headers,
        json={"name": "Security Test", "building_type": "commercial"},
    ).json()
    project_id = proj["id"]

    # Reject .exe
    exe = client.post(
        f"/api/v1/projects/{project_id}/files",
        headers=headers,
        files={"upload": ("malware.exe", b"MZ\x90\x00", "application/octet-stream")},
    )
    assert exe.status_code == 400

    # Reject fake PDF (wrong magic bytes)
    fake_pdf = client.post(
        f"/api/v1/projects/{project_id}/files",
        headers=headers,
        files={"upload": ("fake.pdf", b"not actually a pdf", "application/pdf")},
    )
    assert fake_pdf.status_code == 400

    # Reject empty file
    empty = client.post(
        f"/api/v1/projects/{project_id}/files",
        headers=headers,
        files={"upload": ("empty.png", b"", "image/png")},
    )
    assert empty.status_code == 400

    # Reject corrupted PNG with valid signature
    corrupt_png = client.post(
        f"/api/v1/projects/{project_id}/files",
        headers=headers,
        files={"upload": ("corrupt.png", b"\x89PNG\r\n\x1a\nnot-valid-chunks", "image/png")},
    )
    assert corrupt_png.status_code == 400


def test_cross_tenant_file_and_mutation_isolation(client: TestClient) -> None:
    user_a = register_user(client, email="owner@example.com", full_name="Owner A")
    user_b = register_user(client, email="intruder@example.com", full_name="Intruder B")
    h_a = auth_headers(user_a["access_token"])
    h_b = auth_headers(user_b["access_token"])

    proj = client.post(
        "/api/v1/projects",
        headers=h_a,
        json={"name": "Private Villa", "building_type": "residential"},
    ).json()
    pid = proj["id"]

    up = client.post(
        f"/api/v1/projects/{pid}/files",
        headers=h_a,
        files={"upload": ("secret.png", _make_png_bytes(), "image/png")},
    )
    assert up.status_code == 201
    fid = up.json()["id"]

    # User B cannot update/delete project or upload/list/complete/download files
    assert client.patch(f"/api/v1/projects/{pid}", headers=h_b, json={"name": "Hacked"}).status_code == 403
    assert client.delete(f"/api/v1/projects/{pid}", headers=h_b).status_code == 403
    assert client.get(f"/api/v1/projects/{pid}/files", headers=h_b).status_code == 403
    assert (
        client.post(
            f"/api/v1/projects/{pid}/files",
            headers=h_b,
            files={"upload": ("inject.png", _make_png_bytes(), "image/png")},
        ).status_code
        == 403
    )
    assert client.post(f"/api/v1/files/{fid}/complete", headers=h_b).status_code == 403
    assert client.get(f"/api/v1/files/{fid}/download", headers=h_b).status_code == 403


def test_security_headers_present(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
