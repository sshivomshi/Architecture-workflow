"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { DragEvent, useCallback, useEffect, useRef, useState } from "react";
import { ArrowLeft, CheckCircle2, Download, FileUp, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { api, DrawingFile, ProjectDetail } from "@/lib/api";
import { formatBytes, formatDate, MAX_UPLOAD_MB, validateClientFile } from "@/lib/files";

export default function ProjectDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { user, loading } = useAuth();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [fetching, setFetching] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [uploadMessage, setUploadMessage] = useState<string | null>(null);

  const loadProject = useCallback(async () => {
    if (!params.id) return;
    setFetching(true);
    setError(null);
    try {
      const data = await api.getProject(params.id);
      setProject(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load project.");
    } finally {
      setFetching(false);
    }
  }, [params.id]);

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    }
  }, [loading, user, router]);

  useEffect(() => {
    if (user) loadProject();
  }, [user, loadProject]);

  const handleUpload = async (file: File) => {
    if (!project) return;
    setError(null);
    setUploadMessage(null);
    const clientErr = validateClientFile(file);
    if (clientErr) {
      setError(clientErr);
      return;
    }

    setUploadProgress(0);
    try {
      const uploaded = await api.uploadFileWithProgress(project.id, file, (pct) =>
        setUploadProgress(pct),
      );
      await api.completeFile(uploaded.id);
      setUploadMessage(`Uploaded and verified ${uploaded.original_filename}.`);
      await loadProject();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setUploadProgress(null);
    }
  };

  const onDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) handleUpload(dropped);
  };

  const handleDownload = async (file: DrawingFile) => {
    try {
      const blob = await api.downloadFileBlob(file.id);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = file.original_filename;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Download failed.");
    }
  };

  const handleDelete = async () => {
    if (!project) return;
    if (!window.confirm(`Delete project "${project.name}" and its uploaded file records?`)) {
      return;
    }
    try {
      await api.deleteProject(project.id);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed.");
    }
  };

  if (loading || !user) return null;

  return (
    <AppShell>
      <Link
        href="/dashboard"
        className="mb-4 inline-flex items-center gap-1.5 text-xs font-medium text-muted hover:text-ink"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        Back to dashboard
      </Link>

      {fetching ? (
        <div className="rounded-lg border border-line bg-surface p-8 text-center text-sm text-muted">
          Loading project...
        </div>
      ) : !project ? (
        <div className="rounded-lg border border-red-200 bg-red-50 p-6 text-sm text-red-800">
          {error || "Project not found."}
        </div>
      ) : (
        <>
          <div className="flex flex-wrap items-start justify-between gap-4 border-b border-line pb-5">
            <div>
              <h1 className="text-2xl font-semibold tracking-tight">{project.name}</h1>
              <p className="mt-1 text-sm text-muted">
                {project.description || "No description provided."}
              </p>
              <div className="mt-2 flex flex-wrap gap-2 text-xs text-muted">
                <span className="rounded border border-line bg-surface px-2 py-0.5 capitalize">
                  {project.building_type}
                </span>
                <span className="rounded border border-line bg-surface px-2 py-0.5 capitalize">
                  Status: {project.status}
                </span>
                <span className="rounded border border-line bg-surface px-2 py-0.5">
                  Created {formatDate(project.created_at)}
                </span>
              </div>
            </div>
            <button
              type="button"
              onClick={handleDelete}
              className="inline-flex items-center gap-1.5 rounded-md border border-line bg-surface px-3 py-1.5 text-xs font-medium text-ink hover:bg-red-50 hover:text-red-700"
            >
              <Trash2 className="h-3.5 w-3.5" />
              Delete project
            </button>
          </div>

          {error && (
            <div className="mt-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800">
              {error}
            </div>
          )}
          {uploadMessage && (
            <div className="mt-4 flex items-center gap-2 rounded-md border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs text-emerald-800">
              <CheckCircle2 className="h-4 w-4" />
              {uploadMessage}
            </div>
          )}

          <section className="mt-6">
            <h2 className="mb-2 text-sm font-semibold">Upload architectural drawing</h2>
            <div
              onDragOver={(e) => {
                e.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={onDrop}
              onClick={() => fileInputRef.current?.click()}
              className={`cursor-pointer rounded-lg border-2 border-dashed p-10 text-center transition ${
                dragging ? "border-ink bg-surface" : "border-line bg-surface hover:border-muted"
              }`}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg"
                className="hidden"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) handleUpload(f);
                  e.target.value = "";
                }}
              />
              <FileUp className="mx-auto h-6 w-6 text-muted" />
              <p className="mt-3 text-sm font-medium">
                Drop a PDF, PNG, or JPG drawing here, or click to select
              </p>
              <p className="mt-1 text-xs text-muted">
                Maximum size {MAX_UPLOAD_MB} MB. Original file is preserved immutably with SHA-256
                verification.
              </p>

              {uploadProgress !== null && (
                <div className="mx-auto mt-4 max-w-xs">
                  <div className="h-2 w-full overflow-hidden rounded bg-canvas">
                    <div
                      className="h-full bg-ink transition-all"
                      style={{ width: `${uploadProgress}%` }}
                    />
                  </div>
                  <p className="mt-1 text-xs text-muted">Uploading... {uploadProgress}%</p>
                </div>
              )}
            </div>
          </section>

          <section className="mt-8">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold">Uploaded files ({project.files.length})</h2>
              <span className="text-xs text-muted">
                Scale calibration, OCR &amp; wall detection start in Milestone 2
              </span>
            </div>

            {project.files.length === 0 ? (
              <div className="rounded-lg border border-line bg-surface p-6 text-center text-xs text-muted">
                No drawings uploaded yet.
              </div>
            ) : (
              <div className="overflow-x-auto rounded-lg border border-line bg-surface">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-line bg-canvas font-medium text-muted">
                    <tr>
                      <th className="px-4 py-3">Filename</th>
                      <th className="px-4 py-3">Format</th>
                      <th className="px-4 py-3">Details</th>
                      <th className="px-4 py-3">Size</th>
                      <th className="px-4 py-3">SHA-256</th>
                      <th className="px-4 py-3">Status</th>
                      <th className="px-4 py-3 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {project.files.map((f) => (
                      <tr key={f.id}>
                        <td className="px-4 py-3 font-medium text-ink">{f.original_filename}</td>
                        <td className="px-4 py-3 uppercase text-muted">{f.source_format}</td>
                        <td className="px-4 py-3 text-muted">
                          {f.page_count !== null
                            ? `${f.page_count} page(s)`
                            : f.image_width && f.image_height
                              ? `${f.image_width} × ${f.image_height} px`
                              : "—"}
                        </td>
                        <td className="px-4 py-3 text-muted">{formatBytes(f.file_size_bytes)}</td>
                        <td className="px-4 py-3 font-mono text-[11px] text-muted">
                          {f.sha256_checksum.slice(0, 12)}…
                        </td>
                        <td className="px-4 py-3">
                          <span className="rounded border border-line px-2 py-0.5 capitalize">
                            {f.processing_status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button
                            type="button"
                            onClick={() => handleDownload(f)}
                            className="inline-flex items-center gap-1 font-medium text-ink hover:underline"
                          >
                            <Download className="h-3.5 w-3.5" />
                            Download
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </AppShell>
  );
}
