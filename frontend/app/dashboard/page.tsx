"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Activity, ShieldAlert, Target as TargetIcon, ArrowRight } from "lucide-react";
import { api } from "@/lib/api";
import { useRequireAuth } from "@/lib/hooks";
import { AppShell } from "@/components/AppShell";
import { Card, StatCard, Skeleton, QueryState, StaleStamp, SeverityBadge } from "@/components/ui";
import { PillarRadar, TrendLine } from "@/components/charts";
import { formatDate, scoreColor, gatedGrade } from "@/lib/utils";

export default function DashboardPage() {
  const { ready } = useRequireAuth();

  const runs = useQuery({ queryKey: ["audits"], queryFn: api.listAudits, enabled: ready });
  const metrics = useQuery({ queryKey: ["metrics"], queryFn: api.metrics, enabled: ready });

  const runList = runs.data || [];
  const completed = runList.filter((r) => r.status === "completed");
  const last = completed[0];
  const trend = [...completed]
    .reverse()
    .map((r) => ({ name: `#${r.id}`, score: r.overall_score ?? 0 }))
    .slice(-10);

  return (
    <AppShell>
      <div className="mx-auto max-w-7xl px-5 py-8">
        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="label">Governance command center</p>
            <h1 className="mt-1 text-3xl font-bold text-white">Dashboard</h1>
          </div>
          <div className="flex items-center gap-3">
            <StaleStamp at={runs.dataUpdatedAt} />
            <Link href="/targets" className="btn-primary">
              New audit <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>

        {!ready ? (
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            {[0, 1, 2, 3].map((i) => (
              <Skeleton key={i} className="h-28 w-full" />
            ))}
          </div>
        ) : (
          <>
            {/* KPI cards */}
            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
              <StatCard
                label="Last score"
                value={last?.overall_score != null ? Math.round(last.overall_score) : "—"}
                hint={last ? `Grade ${gatedGrade(last.overall_score, last.pillar_scores as any)}` : "No runs yet"}
                accent={scoreColor(last?.overall_score)}
              />
              <StatCard label="Total audits" value={metrics.data?.audit_runs ?? runList.length} />
              <StatCard label="Findings logged" value={metrics.data?.findings ?? "—"} accent="#FB923C" />
              <StatCard label="Targets" value={metrics.data?.targets ?? "—"} />
            </div>

            {/* Charts (bento) */}
            <div className="mt-6 grid gap-4 lg:grid-cols-2">
              <Card>
                <div className="mb-3 flex items-center gap-2">
                  <ShieldAlert className="h-4 w-4 text-teal" />
                  <h2 className="font-semibold text-white">Pillar posture (latest)</h2>
                </div>
                {last ? (
                  <PillarRadar pillars={last.pillar_scores} />
                ) : (
                  <p className="py-10 text-center text-sm text-slate-500">Run an audit to see pillar scores.</p>
                )}
              </Card>
              <Card>
                <div className="mb-3 flex items-center gap-2">
                  <Activity className="h-4 w-4 text-teal" />
                  <h2 className="font-semibold text-white">Score trend</h2>
                </div>
                {trend.length > 0 ? (
                  <TrendLine data={trend} />
                ) : (
                  <p className="py-10 text-center text-sm text-slate-500">No completed runs yet.</p>
                )}
              </Card>
            </div>

            {/* Recent runs */}
            <div className="mt-6">
              <h2 className="mb-3 font-semibold text-white">Recent runs</h2>
              <QueryState
                isLoading={runs.isLoading}
                isError={runs.isError}
                isEmpty={runList.length === 0}
                onRetry={() => runs.refetch()}
                emptyTitle="No audits yet"
                emptyDescription="Register a target and launch your first governance audit."
                emptyAction={
                  <Link href="/targets" className="btn-primary">
                    <TargetIcon className="h-4 w-4" /> Choose a target
                  </Link>
                }
              >
                <Card className="!p-0">
                  <div className="divide-y divide-white/5">
                    {runList.map((r, i) => (
                      <motion.div
                        key={r.id}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        transition={{ delay: i * 0.03 }}
                      >
                        <Link
                          href={r.status === "completed" ? `/reports/${r.id}` : `/audits/${r.id}`}
                          className="flex items-center justify-between gap-4 px-5 py-4 transition-colors hover:bg-white/[0.03]"
                        >
                          <div className="flex items-center gap-3">
                            <span className="font-mono text-sm text-slate-500">#{r.id}</span>
                            <div>
                              <p className="text-sm font-medium text-white">Audit · {r.mode} mode</p>
                              <p className="text-xs text-slate-500">{formatDate(r.created_at)}</p>
                            </div>
                          </div>
                          <div className="flex items-center gap-3">
                            <RunStatus status={r.status} />
                            {r.overall_score != null && (
                              <span
                                className="text-lg font-bold tabular-nums"
                                style={{ color: scoreColor(r.overall_score) }}
                              >
                                {Math.round(r.overall_score)}
                              </span>
                            )}
                          </div>
                        </Link>
                      </motion.div>
                    ))}
                  </div>
                </Card>
              </QueryState>
            </div>
          </>
        )}
      </div>
    </AppShell>
  );
}

function RunStatus({ status }: { status: string }) {
  if (status === "completed") return <SeverityBadge severity="low" />;
  const map: Record<string, string> = {
    running: "text-teal-bright",
    queued: "text-slate-400",
    failed: "text-severity-critical",
  };
  return (
    <span className={`text-xs font-semibold uppercase tracking-wide ${map[status] || "text-slate-400"}`}>
      {status}
    </span>
  );
}
