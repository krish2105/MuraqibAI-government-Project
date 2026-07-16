"use client";

import { motion } from "framer-motion";
import {
  ShieldAlert,
  AlertTriangle,
  AlertCircle,
  Info,
  CircleDot,
  RefreshCw,
} from "lucide-react";
import { cn, scoreColor } from "@/lib/utils";

export function Card({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn("card p-6", className)}>{children}</div>;
}

// Icon per severity so meaning never relies on color alone (WCAG / colorblind-safe).
const SEVERITY_ICON: Record<string, typeof Info> = {
  critical: ShieldAlert,
  high: AlertTriangle,
  medium: AlertCircle,
  low: Info,
  info: CircleDot,
};

export function SeverityBadge({ severity }: { severity: string }) {
  const map: Record<string, string> = {
    critical: "bg-severity-critical/15 text-severity-critical ring-severity-critical/30",
    high: "bg-severity-high/15 text-severity-high ring-severity-high/30",
    medium: "bg-severity-medium/15 text-severity-medium ring-severity-medium/30",
    low: "bg-severity-low/15 text-severity-low ring-severity-low/30",
    info: "bg-severity-info/15 text-severity-info ring-severity-info/30",
  };
  const Icon = SEVERITY_ICON[severity] || Info;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wide ring-1",
        map[severity] || map.info
      )}
    >
      <Icon className="h-3 w-3" aria-hidden />
      {severity}
    </span>
  );
}

/** Bullet graph: actual value vs a target band — clearer than a gauge for score-vs-target. */
export function BulletGraph({
  value,
  target = 80,
  label,
}: {
  value: number;
  target?: number;
  label?: string;
}) {
  const v = Math.max(0, Math.min(100, value));
  const color = scoreColor(v);
  return (
    <div>
      {label && (
        <div className="mb-1 flex items-center justify-between text-sm">
          <span className="text-slate-300">{label}</span>
          <span className="font-semibold tabular-nums" style={{ color }}>
            {Math.round(v)}
          </span>
        </div>
      )}
      <div className="relative h-3 w-full overflow-hidden rounded-full bg-white/[0.06]">
        {/* qualitative bands */}
        <div className="absolute inset-y-0 left-0 w-[40%] bg-severity-critical/10" />
        <div className="absolute inset-y-0 left-[40%] w-[30%] bg-severity-medium/10" />
        <div className="absolute inset-y-0 left-[70%] right-0 bg-teal/10" />
        {/* actual value */}
        <motion.div
          className="absolute inset-y-0 left-0 rounded-full"
          style={{ background: color }}
          initial={{ width: 0 }}
          animate={{ width: `${v}%` }}
          transition={{ duration: 0.9, ease: "easeOut" }}
        />
        {/* target marker */}
        <div
          className="absolute inset-y-[-2px] w-0.5 bg-white/70"
          style={{ left: `${target}%` }}
          title={`Target ${target}`}
          aria-label={`Target ${target}`}
        />
      </div>
    </div>
  );
}

/** Unified async-panel states: skeleton while loading, error w/ retry, guided empty. */
export function QueryState({
  isLoading,
  isError,
  isEmpty,
  onRetry,
  skeleton,
  emptyTitle = "Nothing here yet",
  emptyDescription,
  emptyAction,
  children,
}: {
  isLoading: boolean;
  isError?: boolean;
  isEmpty?: boolean;
  onRetry?: () => void;
  skeleton?: React.ReactNode;
  emptyTitle?: string;
  emptyDescription?: string;
  emptyAction?: React.ReactNode;
  children: React.ReactNode;
}) {
  if (isLoading) return <>{skeleton ?? <Skeleton className="h-40 w-full" />}</>;
  if (isError)
    return (
      <div className="card grid place-items-center gap-3 p-10 text-center">
        <AlertTriangle className="h-7 w-7 text-severity-high" />
        <p className="text-sm text-slate-300">Couldn’t load this data.</p>
        {onRetry && (
          <button onClick={onRetry} className="btn-ghost !py-2">
            <RefreshCw className="h-4 w-4" /> Retry
          </button>
        )}
      </div>
    );
  if (isEmpty)
    return (
      <EmptyState title={emptyTitle} description={emptyDescription ?? ""} action={emptyAction} />
    );
  return <>{children}</>;
}

/** Small "Data as of HH:MM" stale-timestamp chip. */
export function StaleStamp({ at }: { at?: number }) {
  if (!at) return null;
  const t = new Date(at).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
  return <span className="text-xs text-slate-500">Data as of {t}</span>;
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
      animate={{ opacity: 1, y: 0 }}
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
