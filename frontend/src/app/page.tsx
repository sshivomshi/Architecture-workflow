import Link from "next/link";
import { ArrowRight, Compass, FileUp, Lock, Ruler, ShieldCheck } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-canvas text-ink">
      <header className="border-b border-line bg-surface">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
          <div className="flex items-center gap-2">
            <Compass className="h-5 w-5" />
            <span className="text-sm font-semibold tracking-tight">Plan2BIM AI</span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              href="/login"
              className="rounded-md px-3 py-1.5 text-sm font-medium text-ink hover:bg-canvas"
            >
              Sign in
            </Link>
            <Link
              href="/register"
              className="rounded-md bg-ink px-3.5 py-1.5 text-sm font-medium text-white hover:opacity-90"
            >
              Create account
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-20">
        <div className="max-w-3xl">
          <p className="mb-4 inline-block rounded border border-line bg-surface px-2.5 py-1 text-xs font-medium text-muted">
            Milestone 1 Foundation — Auth, Projects &amp; Drawing Upload
          </p>
          <h1 className="text-4xl font-semibold tracking-tight text-ink sm:text-5xl">
            Convert 2D architectural drawings into structured, reviewable BIM starting models.
          </h1>
          <p className="mt-5 text-base leading-relaxed text-muted">
            Geometry-first and AI-assisted. Every measurement retains its source drawing reference
            and verification status. Never construction-ready or structurally approved without
            professional review.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Link
              href="/register"
              className="inline-flex items-center gap-2 rounded-md bg-ink px-5 py-2.5 text-sm font-medium text-white hover:opacity-90"
            >
              Start a project
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              href="/login"
              className="inline-flex items-center gap-2 rounded-md border border-line bg-surface px-5 py-2.5 text-sm font-medium text-ink hover:bg-canvas"
            >
              Open workspace
            </Link>
          </div>
        </div>

        <div className="mt-16 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            {
              icon: Lock,
              title: "Organization Isolation",
              body: "JWT auth with automatic personal workspace creation and membership checks on every API query.",
              status: "Implemented (M1)",
            },
            {
              icon: FileUp,
              title: "Safe Drawing Upload",
              body: "PDF, PNG, and JPG upload with magic-byte validation, SHA-256 checksums, and immutable storage.",
              status: "Implemented (M1)",
            },
            {
              icon: Ruler,
              title: "Deterministic Geometry",
              body: "Scale calibration, wall reconstruction, and Shapely validation before any 3D or IFC export.",
              status: "Planned (M2–M3)",
            },
            {
              icon: ShieldCheck,
              title: "Traceable Review",
              body: "Confidence stays separate from verification status so experts can review uncertain elements.",
              status: "Planned (M7)",
            },
          ].map((card) => {
            const Icon = card.icon;
            return (
              <div
                key={card.title}
                className="flex flex-col rounded-lg border border-line bg-surface p-5"
              >
                <Icon className="h-5 w-5 text-ink" />
                <h2 className="mt-3 text-sm font-semibold">{card.title}</h2>
                <p className="mt-1.5 flex-1 text-xs leading-relaxed text-muted">{card.body}</p>
                <p className="mt-4 text-[11px] font-medium text-muted">{card.status}</p>
              </div>
            );
          })}
        </div>
      </main>
    </div>
  );
}
