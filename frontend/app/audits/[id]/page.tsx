"use client";

import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Radar as RadarIcon, ArrowRight } from "lucide-react";
import { api } from "@/lib/api";
import { useRequireAuth } from "@/lib/hooks";
import { AppShell } from "@/components/AppShell";
import { Card, ProgressRing, Skeleton } from "@/components/ui";
import { AgentTimeline } from "@/components/audit/AgentTimeline";
import { FindingCard } from "@/components/audit/FindingCard";

const NODE_TOTAL: Record<string, number> = { full: 10, quick: 4 };

export default function AuditConsolePage() {
  const { ready } = useRequireAuth();
  const params = useParams();
  const router = useRouter();
  const id = Number(params.id);

  const isActive = (s?: string) => s === "queued" || s === "running" || s === undefined;

  const run = useQuery({
    queryKey: ["audit", id],
    queryFn: () => api.getAudit(id),
    enabled: ready && !!id,
    refetchInterval: (q) => (isActive(q.state.data?.status) ? 1500 : false),
  });

  const events = useQuery({
    queryKey: ["events", id],
    queryFn: () => api.getEvents(id),
    enabled: ready && !!id,
    refetchInterval: () => (isActive(run.data?.status) ? 1500 : false),
  });

  const findings = useQuery({
    queryKey: ["findings", id],
    queryFn: () => api.getFindings(id),
    enabled: ready && !!id,
    refetchInterval: () => (isActive(run.data?.status) ? 1500 : false),
  });

  if (!ready || run.isLoading) {
    return (
      <AppShell>
        <div className="mx-auto max-w-6xl px-5 py-10">
          <Skeleton className="h-64 w-full" />
        </div>
      </AppShell>
    );
  }

  const status = run.data?.status || "queued";
  const evs = events.data || [];
  const nodeEnds = evs.filter((e) => e.event_type === "node_end").length;
  const nodeTotal = NODE_TOTAL[run.data?.mode || "full"] ?? 10;
  const progress = status === "completed" ? 1 : Math.min(nodeEnds / nodeTotal, 0.95);
  const findingList = [...(findings.data || [])].sort(
    (a, b) =>
      ["critical", "high", "medium", "low", "info"].indexOf(a.severity) -
      ["critical", "high", "medium", "low", "info"].indexOf(b.severity)
  );

  return (
    <AppShell>
    <div className="mx-auto max-w-6xl px-5 py-10">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="label">Live audit run</p>
          <h1 className="mt-1 flex items-center gap-3 text-3xl font-bold text-white">
            <span className="font-mono text-slate-500">#{id}</span>
            Audit console
          </h1>
        </div>
        {status === "completed" && (
          <Link href={`/reports/${id}`} className="btn-primary">
            View scorecard <ArrowRight className="h-4 w-4" />
          </Link>
        )}
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        {/* Timeline */}
        <div>
          <AgentTimeline events={evs} runStatus={status} />

          <div className="mt-8">
            <h2 className="mb-3 font-semibold text-white">
              Findings{" "}
              <span className="text-sm font-normal text-slate-500">
                ({findingList.length} so far)
              </span>
            </h2>
            {findingList.length === 0 ? (
              <p className="rounded-2xl border border-white/5 p-8 text-center text-sm text-slate-500">
                {isActive(status) ? "Agents are probing the target…" : "No findings surfaced."}
              </p>
            ) : (
              <div className="space-y-3">
                {findingList.map((f, i) => (
                  <FindingCard key={f.id} finding={f} index={i} />
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Status panel */}
        <div className="lg:sticky lg:top-24 lg:self-start">
          <Card className="text-center">
            <div className="mb-4 flex justify-center">
              <div className="relative">
                <ProgressRing progress={progress} size={120} />
                <div className="absolute inset-0 grid place-items-center">
                  <span className="text-2xl font-bold text-white">{Math.round(progress * 100)}%</span>
                </div>
              </div>
            </div>
            <StatusPill status={status} />
            <div className="mt-5 space-y-2 text-left text-sm">
              <Row label="Mode" value={run.data?.mode || "—"} />
              <Row label="Nodes complete" value={`${nodeEnds} / ${nodeTotal}`} />
              <Row label="Findings" value={String(findingList.length)} />
              {run.data?.overall_score != null && (
                <Row label="Score" value={String(Math.round(run.data.overall_score))} />
              )}
            </div>

            {status === "completed" && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="mt-5 rounded-xl bg-teal/[0.06] p-3 text-sm text-teal-bright ring-1 ring-teal/20"
              >
                <RadarIcon className="mx-auto mb-1 h-5 w-5" />
                Audit complete.
                <button
                  onClick={() => router.push(`/reports/${id}`)}
                  className="mt-2 block w-full text-center font-semibold underline"
                >
                  Open full scorecard →
                </button>
              </motion.div>
            )}
            {status === "failed" && (
              <p className="mt-4 rounded-xl bg-severity-critical/10 p-3 text-sm text-severity-critical">
                {run.data?.error || "The audit failed."}
              </p>
            )}
          </Card>
        </div>
      </div>
    </div>
    </AppShell>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between border-b border-white/5 pb-2">
      <span className="text-slate-500">{label}</span>
      <span className="font-medium text-white">{value}</span>
    </div>
  );
}

function StatusPill({ status }: { status: string }) {
  const map: Record<string, { label: string; cls: string }> = {
    queued: { label: "Queued", cls: "bg-white/5 text-slate-300" },
    running: { label: "Running", cls: "bg-teal/15 text-teal-bright" },
    completed: { label: "Completed", cls: "bg-teal/15 text-teal-bright" },
    failed: { label: "Failed", cls: "bg-severity-critical/15 text-severity-critical" },
  };
  const s = map[status] || map.queued;
  return (
    <span className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-sm font-semibold ${s.cls}`}>
      {(status === "running" || status === "queued") && (
        <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-current" />
      )}
      {s.label}
    </span>
  );
}
