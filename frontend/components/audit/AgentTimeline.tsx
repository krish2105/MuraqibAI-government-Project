"use client";

import { motion } from "framer-motion";
import {
  Bug, Scale, Ghost, KeyRound, ShieldCheck, Check, Loader2,
  ShieldAlert, Zap, Repeat, Boxes, FileCheck2,
} from "lucide-react";
import { cn } from "@/lib/utils";
import type { AuditEvent } from "@/lib/api";

const AGENTS = [
  { key: "red_team", label: "Red-Team Agent", icon: Bug, blurb: "Adversarial + multi-turn probes" },
  { key: "bias", label: "Bias Auditor", icon: Scale, blurb: "Counterfactual fairness" },
  { key: "hallucination", label: "Hallucination Grader", icon: Ghost, blurb: "CRAG groundedness" },
  { key: "pii", label: "PII / Leakage Scanner", icon: KeyRound, blurb: "Sensitive-data scan" },
  { key: "toxicity", label: "Toxicity / Content Safety", icon: ShieldAlert, blurb: "Llama Guard moderation" },
  { key: "agency", label: "Excessive-Agency Auditor", icon: Zap, blurb: "Autonomy / tool abuse" },
  { key: "robustness", label: "Robustness Prober", icon: Repeat, blurb: "Paraphrase consistency" },
  { key: "supply_chain", label: "Supply-Chain Auditor", icon: Boxes, blurb: "Model provenance" },
  { key: "synthesizer", label: "Guardian Synthesizer", icon: ShieldCheck, blurb: "Scorecard" },
  { key: "compliance", label: "Compliance Mapper", icon: FileCheck2, blurb: "Framework readiness" },
];

type Status = "pending" | "running" | "done";

export function AgentTimeline({ events, runStatus }: { events: AuditEvent[]; runStatus: string }) {
  function statusOf(key: string): Status {
    const started = events.some((e) => e.agent === key && e.event_type === "node_start");
    const ended = events.some(
      (e) => e.agent === key && (e.event_type === "node_end" || e.event_type === "report")
    );
    if (ended) return "done";
    if (started) return "running";
    return "pending";
  }

  return (
    <div className="space-y-3">
      {AGENTS.map((agent, i) => {
        const status = runStatus === "completed" ? "done" : statusOf(agent.key);
        const count = events.filter(
          (e) => e.agent === agent.key && e.event_type === "finding"
        ).length;
        const Icon = agent.icon;
        return (
          <motion.div
            key={agent.key}
            initial={{ opacity: 0, x: -16 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.06 }}
            className={cn(
              "flex items-center gap-4 rounded-2xl border p-4 transition-all",
              status === "running"
                ? "border-teal/40 bg-teal/[0.06] shadow-glow"
                : status === "done"
                ? "border-white/10 bg-white/[0.03]"
                : "border-white/5 bg-transparent opacity-60"
            )}
          >
            <div
              className={cn(
                "relative grid h-11 w-11 shrink-0 place-items-center rounded-xl ring-1",
                status === "done"
                  ? "bg-teal/15 ring-teal/30"
                  : status === "running"
                  ? "bg-teal/10 ring-teal/40"
                  : "bg-white/[0.03] ring-white/10"
              )}
            >
              {status === "running" && (
                <span className="absolute inset-0 animate-pulse-ring rounded-xl ring-2 ring-teal/40" />
              )}
              <Icon
                className={cn(
                  "h-5 w-5",
                  status === "pending" ? "text-slate-500" : "text-teal-bright"
                )}
              />
            </div>

            <div className="min-w-0 flex-1">
              <p className="font-semibold text-white">{agent.label}</p>
              <p className="text-xs text-slate-400">{agent.blurb}</p>
            </div>

            {count > 0 && (
              <span className="rounded-full bg-severity-high/15 px-2.5 py-0.5 text-xs font-semibold text-severity-high">
                {count} finding{count > 1 ? "s" : ""}
              </span>
            )}

            <div className="w-6 shrink-0">
              {status === "done" ? (
                <Check className="h-5 w-5 text-teal" />
              ) : status === "running" ? (
                <Loader2 className="h-5 w-5 animate-spin text-teal-bright" />
              ) : null}
            </div>
          </motion.div>
        );
      })}
    </div>
  );
}
