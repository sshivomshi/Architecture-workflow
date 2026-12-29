"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowRight, FileText, Plus } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { api, Project } from "@/lib/api";
import { formatDate } from "@/lib/files";

export default function DashboardPage() {
  const router = useRouter();
  const { user, loading } = useAuth();
  const [projects, setProjects] = useState<Project[]>([]);
  const [total, setTotal] = useState(0);
  const [fetching, setFetching] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    }
  }, [loading, user, router]);

  useEffect(() => {
    if (!user) return;
    setFetching(true);
    api
      .listProjects(1, 50)
      .then((res) => {
        setProjects(res.items);
        setTotal(res.total);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load projects."))
      .finally(() => setFetching(false));
  }, [user]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-canvas text-sm text-muted">
        Loading workspace...
      </div>
    );
  }

  const totalFiles = projects.reduce((acc, p) => acc + p.file_count, 0);
  const withUploads = projects.filter((p) => p.file_count > 0).length;

  return (
    <AppShell>
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-line pb-5">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Dashboard</h1>
          <p className="mt-1 text-sm text-muted">
            {user.organizations[0]?.name || "Personal workspace"}
          </p>
        </div>
        <Link
          href="/projects/new"
          className="inline-flex items-center gap-2 rounded-md bg-ink px-4 py-2 text-sm font-medium text-white hover:opacity-90"
        >
          <Plus className="h-4 w-4" />
          New project
        </Link>
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-3">
        <div className="rounded-lg border border-line bg-surface p-4">
          <p className="text-xs font-medium text-muted">Total projects</p>
          <p className="mt-2 text-2xl font-semibold">{total}</p>
        </div>
        <div className="rounded-lg border border-line bg-surface p-4">
          <p className="text-xs font-medium text-muted">Uploaded drawings</p>
          <p className="mt-2 text-2xl font-semibold">{totalFiles}</p>
        </div>
        <div className="rounded-lg border border-line bg-surface p-4">
          <p className="text-xs font-medium text-muted">Projects with drawings</p>
          <p className="mt-2 text-2xl font-semibold">{withUploads}</p>
        </div>
      </div>

      <section className="mt-8">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold">Projects</h2>
          <span className="text-xs text-muted">
            Processing &amp; BIM jobs unlock in Milestones 2–5
          </span>
        </div>

        {error && (
          <div className="mb-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800">
            {error}
          </div>
        )}

        {fetching ? (
          <div className="rounded-lg border border-line bg-surface p-8 text-center text-sm text-muted">
            Loading projects...
          </div>
        ) : projects.length === 0 ? (
          <div className="rounded-lg border border-dashed border-line bg-surface p-10 text-center">
            <FileText className="mx-auto h-6 w-6 text-muted" />
            <p className="mt-3 text-sm font-medium">No projects yet</p>
            <p className="mt-1 text-xs text-muted">
              Create your first project to upload PDF, PNG, or JPG floor plans.
            </p>
            <Link
              href="/projects/new"
              className="mt-4 inline-flex items-center gap-2 rounded-md bg-ink px-4 py-2 text-xs font-medium text-white hover:opacity-90"
            >
              Create project
            </Link>
          </div>
        ) : (
          <div className="overflow-hidden rounded-lg border border-line bg-surface">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-line bg-canvas text-xs font-medium text-muted">
                <tr>
                  <th className="px-4 py-3">Name</th>
                  <th className="px-4 py-3">Building type</th>
                  <th className="px-4 py-3">Drawings</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Created</th>
                  <th className="px-4 py-3 text-right">Open</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {projects.map((p) => (
                  <tr key={p.id} className="hover:bg-canvas/60">
                    <td className="px-4 py-3 font-medium">{p.name}</td>
                    <td className="px-4 py-3 capitalize text-muted">{p.building_type}</td>
                    <td className="px-4 py-3 text-muted">{p.file_count}</td>
                    <td className="px-4 py-3">
                      <span className="inline-block rounded border border-line px-2 py-0.5 text-xs capitalize text-ink">
                        {p.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-xs text-muted">{formatDate(p.created_at)}</td>
                    <td className="px-4 py-3 text-right">
                      <Link
                        href={`/projects/${p.id}`}
                        className="inline-flex items-center gap-1 text-xs font-medium text-ink hover:underline"
                      >
                        Manage
                        <ArrowRight className="h-3.5 w-3.5" />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </AppShell>
  );
}
