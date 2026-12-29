"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Box,
  Compass,
  FileCheck2,
  FolderKanban,
  Layers,
  LayoutDashboard,
  LogOut,
  PlusSquare,
  Ruler,
  ShieldCheck,
  Download,
} from "lucide-react";
import { useAuth } from "./AuthProvider";

const ACTIVE_NAV = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/projects/new", label: "New Project", icon: PlusSquare },
];

const PLANNED_NAV = [
  { label: "Scale Calibration", milestone: "M2", icon: Ruler },
  { label: "2D Plan Editor", milestone: "M3", icon: Layers },
  { label: "3D Model Viewer", milestone: "M4", icon: Box },
  { label: "Quality Validation", milestone: "M3", icon: ShieldCheck },
  { label: "Expert Review", milestone: "M7", icon: FileCheck2 },
  { label: "Export Centre", milestone: "M4–M5", icon: Download },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();

  return (
    <div className="flex min-h-screen bg-canvas text-ink">
      <aside className="hidden w-64 shrink-0 flex-col border-r border-line bg-surface md:flex">
        <div className="flex h-14 items-center gap-2 border-b border-line px-5">
          <Compass className="h-5 w-5 text-ink" />
          <Link href="/dashboard" className="text-sm font-semibold tracking-tight">
            Plan2BIM AI
          </Link>
          <span className="ml-auto rounded border border-line px-1.5 py-0.5 text-[10px] font-medium text-muted">
            M1
          </span>
        </div>

        <nav className="flex-1 space-y-6 p-4">
          <div>
            <p className="mb-2 px-2 text-[11px] font-semibold uppercase tracking-wider text-muted">
              Workspace
            </p>
            <div className="space-y-1">
              {ACTIVE_NAV.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center gap-2.5 rounded-md px-2.5 py-2 text-sm transition ${
                      active
                        ? "bg-ink text-white"
                        : "text-ink hover:bg-canvas"
                    }`}
                  >
                    <Icon className="h-4 w-4" />
                    {item.label}
                  </Link>
                );
              })}
            </div>
          </div>

          <div>
            <p className="mb-2 px-2 text-[11px] font-semibold uppercase tracking-wider text-muted">
              Planned Modules
            </p>
            <div className="space-y-1">
              {PLANNED_NAV.map((item) => {
                const Icon = item.icon;
                return (
                  <div
                    key={item.label}
                    className="flex cursor-not-allowed items-center gap-2.5 rounded-md px-2.5 py-1.5 text-xs text-muted"
                    title={`Planned for ${item.milestone}`}
                  >
                    <Icon className="h-3.5 w-3.5" />
                    <span>{item.label}</span>
                    <span className="ml-auto rounded bg-canvas px-1.5 py-0.5 text-[10px]">
                      {item.milestone}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        </nav>

        {user && (
          <div className="border-t border-line p-4">
            <div className="mb-2 flex items-center gap-2">
              <FolderKanban className="h-4 w-4 text-muted" />
              <div className="min-w-0">
                <p className="truncate text-xs font-medium">{user.full_name}</p>
                <p className="truncate text-[11px] text-muted">{user.email}</p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => {
                logout();
                router.push("/login");
              }}
              className="flex w-full items-center justify-center gap-2 rounded-md border border-line px-3 py-1.5 text-xs font-medium text-ink hover:bg-canvas"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign out
            </button>
          </div>
        )}
      </aside>

      <main className="flex-1 overflow-x-hidden">
        <div className="mx-auto max-w-6xl px-6 py-8">{children}</div>
      </main>
    </div>
  );
}
