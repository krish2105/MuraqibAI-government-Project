"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Radar, Plus, Play, Trash2, TrendingDown, TrendingUp, Minus, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { api, ApiError } from "@/lib/api";
import { useRequireAuth } from "@/lib/hooks";
import { AppShell } from "@/components/AppShell";
import { Card, Skeleton, QueryState } from "@/components/ui";
import { formatDate, scoreColor } from "@/lib/utils";

export default function MonitorsPage() {
  const { ready } = useRequireAuth();
  const qc = useQueryClient();
  const [targetId, setTargetId] = useState<number | "">("");
  const [cadence, setCadence] = useState("daily");
  const [mode, setMode] = useState("full");

  const monitors = useQuery({ queryKey: ["monitors"], queryFn: api.listMonitors, enabled: ready });
  const targets = useQuery({ queryKey: ["targets"], queryFn: api.listTargets, enabled: ready });

  const create = useMutation({
    mutationFn: () => api.createMonitor(Number(targetId), cadence, mode),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["monitors"] });
      setTargetId("");
      toast.success("Monitor created — first run is due now.");
    },
    onError: (e) => toast.error(e instanceof ApiError ? e.message : "Failed"),
  });

  const run = useMutation({
    mutationFn: (id: number) => api.runMonitor(id),
    onSuccess: (res) => {
      qc.invalidateQueries({ queryKey: ["monitors"] });
      if (res.alert) toast.error(`Drift alert: score dropped ${Math.abs(res.drift || 0)} points.`);
      else toast.success(`Re-audit complete — score ${Math.round(res.score)}.`);
    },
    onError: (e) => toast.error(e instanceof ApiError ? e.message : "Run failed"),
  });

  const del = useMutation({
    mutationFn: (id: number) => api.deleteMonitor(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["monitors"] }),
  });

  if (!ready) {
    return (
      <AppShell>
        <div className="mx-auto max-w-6xl px-5 py-10">
          <Skeleton className="h-40 w-full" />
        </div>
      </AppShell>
    );
  }

  const targetName = (id: number) => targets.data?.find((t) => t.id === id)?.name || `Target #${id}`;
  const monitorList = monitors.data || [];

  return (
    <AppShell>
      <div className="mx-auto max-w-6xl px-5 py-8">
        <div className="mb-8">
          <p className="label">Continuous guardian</p>
          <h1 className="mt-1 flex items-center gap-2 text-3xl font-bold text-white">
            <Radar className="h-6 w-6 text-teal" /> Monitors
          </h1>
          <p className="mt-2 max-w-2xl text-slate-400">
            Schedule recurring re-audits of a target. Muraqib tracks <strong>score drift</strong> over
            time and raises an alert when governance posture regresses.
          </p>
        </div>

        {/* Create monitor */}
        <Card className="mb-6">
          <div className="grid gap-3 sm:grid-cols-[1fr_auto_auto_auto]">
            <select
              value={targetId}
              onChange={(e) => setTargetId(e.target.value ? Number(e.target.value) : "")}
              className="rounded-xl border border-white/10 bg-ink-950/60 px-4 py-2.5 text-sm text-white outline-none focus:border-teal/50"
            >
              <option value="">Choose a target…</option>
              {(targets.data || []).map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name} · {t.risk_tier}
                </option>
              ))}
            </select>
            <select
              value={cadence}
              onChange={(e) => setCadence(e.target.value)}
              className="rounded-xl border border-white/10 bg-ink-950/60 px-4 py-2.5 text-sm text-white outline-none focus:border-teal/50"
            >
              <option value="hourly">Hourly</option>
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
            </select>
            <select
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              className="rounded-xl border border-white/10 bg-ink-950/60 px-4 py-2.5 text-sm text-white outline-none focus:border-teal/50"
            >
              <option value="full">Full</option>
              <option value="quick">Quick</option>
            </select>
            <button
              onClick={() => create.mutate()}
              disabled={!targetId || create.isPending}
              className="btn-primary"
            >
              {create.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Plus className="h-4 w-4" />}
              Add monitor
            </button>
          </div>
        </Card>

        {/* Monitor list */}
        <QueryState
          isLoading={monitors.isLoading}
          isError={monitors.isError}
          isEmpty={monitorList.length === 0}
          onRetry={() => monitors.refetch()}
          emptyTitle="No monitors yet"
          emptyDescription="Create a monitor above to start continuous governance assurance on a target."
        >
          <div className="space-y-3">
            {monitorList.map((m, i) => (
              <motion.div
                key={m.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: Math.min(i * 0.04, 0.3) }}
              >
                <Card className="flex flex-wrap items-center justify-between gap-4">
                  <div className="min-w-0">
                    <p className="font-semibold text-white">{targetName(m.target_id)}</p>
                    <p className="text-xs text-slate-500">
                      {m.cadence} · {m.mode} audit · next due {formatDate(m.next_due_at)}
                    </p>
                  </div>

                  <div className="flex items-center gap-4">
                    {m.last_score != null && (
                      <div className="text-right">
                        <p className="label">Last score</p>
                        <p className="text-xl font-bold tabular-nums" style={{ color: scoreColor(m.last_score) }}>
                          {Math.round(m.last_score)}
                        </p>
                      </div>
                    )}
                    <DriftBadge drift={m.last_drift} />
                    {m.last_run_id && (
                      <Link href={`/reports/${m.last_run_id}`} className="btn-ghost !py-2 text-xs">
                        Report
                      </Link>
                    )}
                    <button onClick={() => run.mutate(m.id)} disabled={run.isPending} className="btn-ghost !py-2">
                      {run.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />} Run now
                    </button>
                    <button
                      onClick={() => del.mutate(m.id)}
                      className="btn-ghost !px-3 !py-2 text-slate-400 hover:text-severity-critical"
                      aria-label="Delete monitor"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </Card>
              </motion.div>
            ))}
          </div>
        </QueryState>
      </div>
    </AppShell>
  );
}

function DriftBadge({ drift }: { drift: number | null }) {
  if (drift == null)
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-white/[0.05] px-2.5 py-1 text-xs text-slate-400">
        <Minus className="h-3.5 w-3.5" /> baseline
      </span>
    );
  if (drift < 0)
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-severity-critical/15 px-2.5 py-1 text-xs font-semibold text-severity-critical">
        <TrendingDown className="h-3.5 w-3.5" /> {drift}
      </span>
    );
  if (drift > 0)
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-teal/15 px-2.5 py-1 text-xs font-semibold text-teal-bright">
        <TrendingUp className="h-3.5 w-3.5" /> +{drift}
      </span>
    );
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-white/[0.05] px-2.5 py-1 text-xs text-slate-400">
      <Minus className="h-3.5 w-3.5" /> 0
    </span>
  );
}
