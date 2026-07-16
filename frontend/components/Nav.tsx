"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ShieldCheck, LogOut } from "lucide-react";
import { useAuth } from "@/lib/store";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/targets", label: "Targets" },
];

// Authenticated routes use the AppShell sidebar; /shared has its own public header.
const SHELL_ROUTES = ["/dashboard", "/targets", "/monitors", "/audits", "/reports", "/shared"];

export function Nav() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout, hydrated } = useAuth();
  const [scrolled, setScrolled] = useState(false);

  const inShell = SHELL_ROUTES.some((r) => pathname.startsWith(r));

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  if (inShell) return null;

  return (
    <header
      className={cn(
        "sticky top-0 z-50 transition-all",
        scrolled ? "glass-strong shadow-panel" : "bg-transparent"
      )}
    >
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-3.5">
        <Link href="/" className="group flex items-center gap-2.5">
          <span className="relative grid h-9 w-9 place-items-center rounded-xl bg-teal/15 ring-1 ring-teal/30">
            <ShieldCheck className="h-5 w-5 text-teal-bright" />
          </span>
          <span className="text-lg font-bold tracking-tight text-white">
            Muraqib<span className="text-teal">.</span>AI
          </span>
        </Link>

        <div className="hidden items-center gap-1 md:flex">
          {hydrated && user
            ? LINKS.map((l) => (
                <Link
                  key={l.href}
                  href={l.href}
                  className={cn(
                    "rounded-lg px-3.5 py-2 text-sm font-medium transition-colors",
                    pathname.startsWith(l.href)
                      ? "bg-white/10 text-white"
                      : "text-slate-300 hover:text-white"
                  )}
                >
                  {l.label}
                </Link>
              ))
            : null}
        </div>

        <div className="flex items-center gap-3">
          {hydrated && user ? (
            <>
              <span className="hidden text-sm text-slate-400 sm:inline">{user.email}</span>
              <button
                onClick={() => {
                  logout();
                  router.push("/");
                }}
                className="btn-ghost !px-3 !py-2"
                aria-label="Log out"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </>
          ) : (
            <Link href="/login" className="btn-primary">
              Launch Console
            </Link>
          )}
        </div>
      </nav>
    </header>
  );
}
