"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

export function Card({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn("card p-6", className)}>{children}</div>;
}

export function SeverityBadge({ severity }: { severity: string }) {
  const map: Record<string, string> = {
    critical: "bg-severity-critical/15 text-severity-critical ring-severity-critical/30",
    high: "bg-severity-high/15 text-severity-high ring-severity-high/30",
    medium: "bg-severity-medium/15 text-severity-medium ring-severity-medium/30",
    low: "bg-severity-low/15 text-severity-low ring-severity-low/30",
    info: "bg-severity-info/15 text-severity-info ring-severity-info/30",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wide ring-1",
        map[severity] || map.info
      )}
    >
      {severity}
    </span>
  );
}

export function FrameworkBadge({ label }: { label: string }) {
  return (
    <span className="inline-flex items-center rounded-md bg-white/[0.06] px-2 py-0.5 font-mono text-[11px] text-teal-bright ring-1 ring-white/10">
      {label}
    </span>
  );
}

export function StatCard({
  label,
  value,
  hint,
  accent,
}: {
  label: string;
  value: React.ReactNode;
  hint?: string;
  accent?: string;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      className="card p-5"
    >
      <p className="label">{label}</p>
      <p className="mt-2 text-3xl font-bold tabular-nums" style={{ color: accent || "#fff" }}>
        {value}
      </p>
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
    </motion.div>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return (
    <div className={cn("relative overflow-hidden rounded-xl bg-white/[0.04]", className)}>
      <div className="absolute inset-0 -translate-x-full animate-shimmer bg-gradient-to-r from-transparent via-white/10 to-transparent" />
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="card grid place-items-center gap-3 p-12 text-center">
      <h3 className="text-lg font-semibold text-white">{title}</h3>
      <p className="max-w-md text-sm text-slate-400">{description}</p>
      {action}
    </div>
  );
}

export function ProgressRing({ progress, size = 56 }: { progress: number; size?: number }) {
  const r = size / 2 - 5;
  const circ = 2 * Math.PI * r;
  return (
    <svg width={size} height={size} className="-rotate-90">
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={5} />
      <motion.circle
        cx={size / 2}
        cy={size / 2}
        r={r}
        fill="none"
        stroke="#2DD4BF"
        strokeWidth={5}
        strokeLinecap="round"
        strokeDasharray={circ}
        animate={{ strokeDashoffset: circ - (Math.max(0, Math.min(1, progress)) * circ) }}
        transition={{ duration: 0.6 }}
      />
    </svg>
  );
}
