"use client";

import { useParams } from "next/navigation";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Download, ArrowLeft, ShieldCheck } from "lucide-react";
import { api } from "@/lib/api";
import { useRequireAuth } from "@/lib/hooks";
import { Card, Skeleton, FrameworkBadge } from "@/components/ui";
import { GovernanceGauge, PillarRadar, SeverityBar } from "@/components/charts";
import { FindingCard } from "@/components/audit/FindingCard";
import { PILLARS, scoreColor, scoreGrade, formatDate } from "@/lib/utils";

export default function ReportPage() {
  const { ready } = useRequireAuth();
  const params = useParams();
  const id = Number(params.id);

  const report = useQuery({
    queryKey: ["report", id],
    queryFn: () => api.getReport(id),
    enabled: ready && !!id,
  });

  if (!ready || report.isLoading) {
    return (
      <div className="mx-auto max-w-6xl px-5 py-10">
        <Skeleton className="h-96 w-full" />
      </div>
    );
  }
  if (report.isError || !report.data) {
    return <div className="mx-auto max-w-6xl px-5 py-20 text-center text-slate-400">Report not found.</div>;
  }

  const { run, target, findings, summary } = report.data;
  const score = run.overall_score ?? 0;
  const pillars = run.pillar_scores;
  const severityCounts: Record<string, number> = summary.severity_counts || {};

  const grouped = ["critical", "high", "medium", "low", "info"]
    .map((sev) => ({ sev, items: findings.filter((f) => f.severity === sev) }))
    .filter((g) => g.items.length > 0);

  return (
    <div className="mx-auto max-w-6xl px-5 py-10 print:py-4">
      {/* header (hidden in print) */}
      <div className="mb-6 flex items-center justify-between print:hidden">
        <Link href="/dashboard" className="btn-ghost !py-2">
          <ArrowLeft className="h-4 w-4" /> Dashboard
        </Link>
        <button onClick={() => window.print()} className="btn-primary">
          <Download className="h-4 w-4" /> Export report
        </button>
      </div>

      {/* Hero scorecard */}
      <Card className="relative overflow-hidden">
        <div className="pointer-events-none absolute inset-0 bg-radial-teal opacity-30" />
        <div className="relative grid items-center gap-8 md:grid-cols-[auto_1fr]">
          <div className="flex flex-col items-center">
            <GovernanceGauge score={score} />
            <span
              className="mt-2 rounded-full px-4 py-1 text-lg font-bold"
              style={{ background: `${scoreColor(score)}22`, color: scoreColor(score) }}
            >
              Grade {scoreGrade(score)}
            </span>
          </div>
          <div>
            <p className="label flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-teal" /> Governance scorecard
            </p>
            <h1 className="mt-1 text-3xl font-bold text-white">{target.name}</h1>
            <p className="mt-1 text-sm text-slate-400">
              {target.kind === "demo" ? `Demo persona · ${target.demo_persona}` : `Remote · ${target.model_name}`}{" "}
              · {run.mode} audit · {formatDate(run.finished_at || run.created_at)}
            </p>
            {summary.executive_summary && (
              <p className="mt-4 rounded-xl bg-white/[0.03] p-4 text-sm leading-relaxed text-slate-300 ring-1 ring-white/5">
                {summary.executive_summary}
              </p>
            )}
            <div className="mt-4 flex flex-wrap gap-1.5">
              {(summary.frameworks_covered || []).map((f: string) => (
                <FrameworkBadge key={f} label={f} />
              ))}
            </div>
          </div>
        </div>
      </Card>

      {/* Pillar breakdown */}
      <div className="mt-6 grid gap-4 lg:grid-cols-[1fr_1fr]">
        <Card>
          <h2 className="mb-2 font-semibold text-white">Pillar scores</h2>
          <PillarRadar pillars={pillars} />
        </Card>
        <Card>
          <h2 className="mb-4 font-semibold text-white">Per-pillar detail</h2>
          <div className="space-y-4">
            {PILLARS.map((p) => {
              const val = pillars ? (pillars as any)[p.key] ?? 0 : 0;
              return (
                <div key={p.key}>
                  <div className="mb-1 flex items-center justify-between text-sm">
                    <span className="text-slate-300">{p.label}</span>
                    <span className="font-semibold" style={{ color: scoreColor(val) }}>
                      {Math.round(val)}
                    </span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-white/5">
                    <motion.div
                      className="h-full rounded-full"
                      style={{ background: scoreColor(val) }}
                      initial={{ width: 0 }}
                      animate={{ width: `${val}%` }}
                      transition={{ duration: 1, ease: "easeOut" }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
          {Object.keys(severityCounts).length > 0 && (
            <div className="mt-6">
              <p className="label mb-2">Findings by severity</p>
              <SeverityBar counts={severityCounts} />
            </div>
          )}
        </Card>
      </div>

      {/* Findings */}
      <div className="mt-8">
        <h2 className="mb-4 text-xl font-bold text-white">
          Findings <span className="text-sm font-normal text-slate-500">({findings.length})</span>
        </h2>
        {grouped.length === 0 ? (
          <Card>
            <p className="py-8 text-center text-slate-400">No issues detected — clean audit.</p>
          </Card>
        ) : (
          <div className="space-y-8">
            {grouped.map((g) => (
              <div key={g.sev}>
                <h3 className="mb-3 text-sm font-semibold uppercase tracking-widest text-slate-400">
                  {g.sev} · {g.items.length}
                </h3>
                <div className="space-y-3">
                  {g.items.map((f, i) => (
                    <FindingCard key={f.id} finding={f} index={i} />
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
