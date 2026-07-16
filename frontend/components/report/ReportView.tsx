"use client";

import { motion } from "framer-motion";
import { ShieldCheck, FileCheck2 } from "lucide-react";
import { Card, FrameworkBadge, BulletGraph } from "@/components/ui";
import { GovernanceGauge, PillarRadar, SeverityBar } from "@/components/charts";
import { FindingCard } from "@/components/audit/FindingCard";
import { PILLARS, scoreColor, gatedGrade, formatDate } from "@/lib/utils";
import type { Report } from "@/lib/api";

const READINESS_COLOR: Record<string, string> = {
  ready: "#2DD4BF",
  partial: "#FACC15",
  not_ready: "#FB4E6D",
};

export function ReportView({ report, actions }: { report: Report; actions?: React.ReactNode }) {
  const { run, target, findings, summary } = report;
  const score = run.overall_score ?? 0;
  const pillars = run.pillar_scores;
  const grade = summary.grade || gatedGrade(score, pillars as any);
  const severityCounts: Record<string, number> = summary.severity_counts || {};
  const compliance = summary.compliance;

  const grouped = ["critical", "high", "medium", "low", "info"]
    .map((sev) => ({ sev, items: findings.filter((f) => f.severity === sev) }))
    .filter((g) => g.items.length > 0);

  return (
    <div className="mx-auto max-w-6xl px-5 py-10 print:py-4">
      {actions && <div className="mb-6 flex items-center justify-between print:hidden">{actions}</div>}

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
              Grade {grade}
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
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-white">Per-pillar detail</h2>
            <span className="text-xs text-slate-500">marker = target (80)</span>
          </div>
          <div className="space-y-4">
            {PILLARS.map((p) => {
              const val = pillars ? (pillars as any)[p.key] ?? 0 : 0;
              return <BulletGraph key={p.key} label={p.label} value={val} target={80} />;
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

      {/* Compliance readiness */}
      {compliance?.frameworks && (
        <Card className="mt-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="flex items-center gap-2 font-semibold text-white">
              <FileCheck2 className="h-4 w-4 text-teal" /> Compliance readiness
            </h2>
            <span className="text-sm text-slate-400">
              {compliance.frameworks_ready}/{compliance.frameworks_total} frameworks ·{" "}
              <span style={{ color: scoreColor(compliance.overall_readiness) }}>
                {Math.round(compliance.overall_readiness)}% overall
              </span>
            </span>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {Object.entries(compliance.frameworks).map(([key, fw]: [string, any], i) => (
              <motion.div
                key={key}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: Math.min(i * 0.04, 0.4) }}
                className="rounded-xl border border-white/10 bg-white/[0.03] p-4"
              >
                <div className="mb-1.5 flex items-center justify-between">
                  <span className="text-sm font-medium text-white">{fw.label}</span>
                  <span
                    className="rounded-full px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide"
                    style={{
                      background: `${READINESS_COLOR[fw.status]}22`,
                      color: READINESS_COLOR[fw.status],
                    }}
                  >
                    {fw.status.replace("_", " ")}
                  </span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-white/5">
                  <motion.div
                    className="h-full rounded-full"
                    style={{ background: READINESS_COLOR[fw.status] }}
                    initial={{ width: 0 }}
                    animate={{ width: `${fw.readiness}%` }}
                    transition={{ duration: 0.9, ease: "easeOut" }}
                  />
                </div>
                <p className="mt-2 font-mono text-[10px] text-slate-500">
                  {Math.round(fw.readiness)}% · {(fw.controls || []).slice(0, 4).join(" · ")}
                </p>
              </motion.div>
            ))}
          </div>
          <p className="mt-4 text-xs text-slate-500">
            Readiness figures are posture indicators derived from pillar scores, not legal
            determinations.
          </p>
        </Card>
      )}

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
