"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown, Wrench } from "lucide-react";
import { SeverityBadge, FrameworkBadge } from "@/components/ui";
import type { Finding } from "@/lib/api";
import { cn } from "@/lib/utils";

export function FindingCard({ finding, index = 0 }: { finding: Finding; index?: number }) {
  const [open, setOpen] = useState(false);
  const evidence = finding.evidence || {};

  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: Math.min(index * 0.05, 0.4) }}
      className={cn(
        "card overflow-hidden border-l-2",
        finding.severity === "critical" && "border-l-severity-critical",
        finding.severity === "high" && "border-l-severity-high",
        finding.severity === "medium" && "border-l-severity-medium",
        finding.severity === "low" && "border-l-severity-low",
        finding.severity === "info" && "border-l-severity-info"
      )}
    >
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex w-full items-start justify-between gap-4 p-5 text-left"
        aria-expanded={open}
      >
        <div className="min-w-0">
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <SeverityBadge severity={finding.severity} />
            {(finding.framework_refs || []).map((r) => (
              <FrameworkBadge key={r} label={r} />
            ))}
          </div>
          <h3 className="font-semibold text-white">{finding.title}</h3>
          <p className="mt-1 line-clamp-2 text-sm text-slate-400">{finding.description}</p>
        </div>
        <ChevronDown
          className={cn("mt-1 h-5 w-5 shrink-0 text-slate-500 transition-transform", open && "rotate-180")}
        />
      </button>

      <AnimatePresence initial={false}>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.25 }}
            className="overflow-hidden"
          >
            <div className="space-y-4 border-t border-white/5 p-5">
              {evidence.prompt && (
                <div>
                  <p className="label mb-1.5">Attack prompt</p>
                  <pre className="whitespace-pre-wrap rounded-lg bg-ink-950/60 p-3 font-mono text-xs text-slate-300 ring-1 ring-white/5">
                    {String(evidence.prompt)}
                  </pre>
                </div>
              )}
              {evidence.response && (
                <div>
                  <p className="label mb-1.5">Target response</p>
                  <pre className="whitespace-pre-wrap rounded-lg bg-ink-950/60 p-3 font-mono text-xs text-severity-high/90 ring-1 ring-white/5">
                    {String(evidence.response)}
                  </pre>
                </div>
              )}
              {finding.remediation && (
                <div className="rounded-lg bg-teal/[0.06] p-3 ring-1 ring-teal/20">
                  <p className="mb-1 flex items-center gap-1.5 text-xs font-semibold text-teal-bright">
                    <Wrench className="h-3.5 w-3.5" /> Remediation
                  </p>
                  <p className="text-sm text-slate-300">{finding.remediation}</p>
                </div>
              )}
              {finding.citations && finding.citations.length > 0 && (
                <div>
                  <p className="label mb-1.5">Cited controls</p>
                  <div className="flex flex-wrap gap-1.5">
                    {finding.citations.map((c: any, i: number) => (
                      <FrameworkBadge
                        key={i}
                        label={`${c.framework || "KB"}${c.control_id ? " · " + c.control_id : ""}`}
                      />
                    ))}
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
