"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import {
  ShieldCheck,
  LayoutDashboard,
  Target as TargetIcon,
  Radar,
  LogOut,
  Activity,
} from "lucide-react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/store";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/targets", label: "Targets", icon: TargetIcon },
  { href: "/monitors", label: "Monitors", icon: Radar },
];

/** Command-center layout: fixed left sidebar (md+) + top bar (mobile) + content. */
export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();

  // Lightweight liveness indicator in the sidebar footer.
  const health = useQuery({
    queryKey: ["health"],
    queryFn: api.health,
    refetchInterval: 60_000,
    retry: false,
  });
  const apiUp = health.data?.status === "ok";

  function signOut() {
    logout();
    router.push("/");
  }

  return (
    <div className="flex min-h-screen">
      {/* Sidebar (md+) */}
      <aside className="sticky top-0 hidden h-screen w-60 shrink-0 flex-col border-r border-white/5 bg-ink-900/60 backdrop-blur-xl md:flex">
        <Link href="/" className="flex items-center gap-2.5 px-5 py-5">
          <span className="grid h-9 w-9 place-items-center rounded-xl bg-teal/15 ring-1 ring-teal/30">
            <ShieldCheck className="h-5 w-5 text-teal-bright" />
          </span>
          <span className="text-lg font-bold tracking-tight text-white">
            Muraqib<span className="text-teal">.</span>AI
          </span>
        </Link>

        <nav className="flex-1 space-y-1 px-3">
          {NAV.map((item) => {
            const active = pathname.startsWith(item.href);
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={active ? "page" : undefined}
                className={cn(
                  "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors",
                  active
                    ? "bg-teal/10 text-white ring-1 ring-teal/25"
                    : "text-slate-400 hover:bg-white/[0.04] hover:text-white"
                )}
              >
                <Icon className={cn("h-4.5 w-4.5", active ? "text-teal-bright" : "")} />
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="space-y-3 border-t border-white/5 p-4">
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <span
              className={cn(
                "h-1.5 w-1.5 rounded-full",
                apiUp ? "bg-teal animate-pulse" : "bg-severity-critical"
              )}
            />
            <Activity className="h-3.5 w-3.5" />
            API {apiUp ? "operational" : health.isLoading ? "checking…" : "unreachable"}
          </div>
          <div className="truncate text-xs text-slate-400">{user?.email}</div>
          <button onClick={signOut} className="btn-ghost w-full !py-2 text-sm">
            <LogOut className="h-4 w-4" /> Sign out
          </button>
        </div>
      </aside>

      {/* Mobile top bar */}
      <div className="flex min-w-0 flex-1 flex-col">
        <div className="sticky top-0 z-40 flex items-center justify-between border-b border-white/5 bg-ink-900/70 px-4 py-3 backdrop-blur-xl md:hidden">
          <Link href="/" className="flex items-center gap-2">
            <ShieldCheck className="h-5 w-5 text-teal-bright" />
            <span className="font-bold text-white">Muraqib.AI</span>
          </Link>
          <div className="flex items-center gap-1">
            {NAV.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "rounded-lg px-3 py-1.5 text-sm",
                  pathname.startsWith(item.href) ? "bg-white/10 text-white" : "text-slate-400"
                )}
              >
                {item.label}
              </Link>
            ))}
            <button onClick={signOut} className="btn-ghost !px-2.5 !py-1.5" aria-label="Sign out">
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>

        <div className="min-w-0 flex-1">{children}</div>
      </div>
    </div>
  );
}
