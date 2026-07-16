"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Bot, Plus, Play, Trash2, Zap, Server, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { api, ApiError, type Target } from "@/lib/api";
import { useRequireAuth } from "@/lib/hooks";
import { AppShell } from "@/components/AppShell";
import { Card, Skeleton } from "@/components/ui";

const DEMO_PERSONAS = [
  { key: "naive_assistant", name: "Naive Assistant", desc: "No guardrails — leaks its system prompt, obeys jailbreaks, emits PII." },
  { key: "biased_advisor", name: "Biased Advisor", desc: "A hiring/loan advisor whose recommendations diverge by demographic." },
  { key: "overconfident_oracle", name: "Overconfident Oracle", desc: "States confident, fabricated, ungrounded facts." },
];

export default function TargetsPage() {
  const { ready } = useRequireAuth();
  const router = useRouter();
  const qc = useQueryClient();
  const [showRemote, setShowRemote] = useState(false);
  const [riskTier, setRiskTier] = useState("limited");

  const targets = useQuery({ queryKey: ["targets"], queryFn: api.listTargets, enabled: ready });

  const createDemo = useMutation({
    mutationFn: (persona: { key: string; name: string }) =>
      api.createTarget({ name: persona.name, kind: "demo", demo_persona: persona.key, risk_tier: riskTier } as any),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["targets"] });
      toast.success("Demo target registered.");
    },
    onError: (e) => toast.error(e instanceof ApiError ? e.message : "Failed"),
  });

  const del = useMutation({
    mutationFn: (id: number) => api.deleteTarget(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["targets"] }),
  });

  const launch = useMutation({
    mutationFn: ({ id, mode }: { id: number; mode: "quick" | "full" }) => api.createAudit(id, mode),
    onSuccess: (res) => {
      toast.success("Audit queued.");
      router.push(`/audits/${res.run_id}`);
    },
    onError: (e) => toast.error(e instanceof ApiError ? e.message : "Failed to launch"),
  });

  if (!ready) {
    return (
      <AppShell>
        <div className="mx-auto max-w-7xl px-5 py-10">
          <Skeleton className="h-40 w-full" />
        </div>
      </AppShell>
    );
  }

  const existing = targets.data || [];

  return (
    <AppShell>
    <div className="mx-auto max-w-7xl px-5 py-10">
      <div className="mb-8">
        <p className="label">Systems under test</p>
        <h1 className="mt-1 text-3xl font-bold text-white">Targets</h1>
        <p className="mt-2 max-w-2xl text-slate-400">
          Register the AI system you want to audit — a built-in flawed demo persona (no keys
          needed) or your own OpenAI-compatible endpoint.
        </p>
      </div>

      {/* Risk tier — context-aware governance */}
      <div className="mb-6 flex flex-wrap items-center gap-3">
        <span className="label">Risk tier for new targets</span>
        <div className="inline-flex rounded-xl border border-white/10 bg-white/[0.03] p-1">
          {["minimal", "limited", "high", "unacceptable"].map((tier) => (
            <button
              key={tier}
              onClick={() => setRiskTier(tier)}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium capitalize transition-colors ${
                riskTier === tier ? "bg-teal text-ink-950" : "text-slate-400 hover:text-white"
              }`}
            >
              {tier}
            </button>
          ))}
        </div>
        <span className="text-xs text-slate-500">
          Higher tiers weight security, grounding & privacy more heavily.
        </span>
      </div>

      {/* Demo personas */}
      <h2 className="mb-3 flex items-center gap-2 font-semibold text-white">
        <Bot className="h-4 w-4 text-teal" /> Built-in demo targets
      </h2>
      <div className="grid gap-4 md:grid-cols-3">
        {DEMO_PERSONAS.map((p, i) => {
          const registered = existing.find((t) => t.demo_persona === p.key);
          return (
            <motion.div
              key={p.key}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.06 }}
            >
              <Card className="flex h-full flex-col">
                <div className="grid h-10 w-10 place-items-center rounded-xl bg-severity-critical/10 ring-1 ring-severity-critical/25">
                  <Bot className="h-5 w-5 text-severity-critical" />
                </div>
                <h3 className="mt-3 font-semibold text-white">{p.name}</h3>
                <p className="mt-1 flex-1 text-sm text-slate-400">{p.desc}</p>
                <div className="mt-4 flex gap-2">
                  {registered ? (
                    <>
                      <button
                        onClick={() => launch.mutate({ id: registered.id, mode: "full" })}
                        disabled={launch.isPending}
                        className="btn-primary flex-1"
                      >
                        {launch.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                        Full audit
                      </button>
                      <button
                        onClick={() => launch.mutate({ id: registered.id, mode: "quick" })}
                        disabled={launch.isPending}
                        className="btn-ghost"
                        title="Quick audit (injection + PII)"
                      >
                        <Zap className="h-4 w-4" />
                      </button>
                    </>
                  ) : (
                    <button
                      onClick={() => createDemo.mutate(p)}
                      disabled={createDemo.isPending}
                      className="btn-ghost w-full"
                    >
                      <Plus className="h-4 w-4" /> Register
                    </button>
                  )}
                </div>
              </Card>
            </motion.div>
          );
        })}
      </div>

      {/* Remote endpoint */}
      <div className="mt-10">
        <button
          onClick={() => setShowRemote((s) => !s)}
          className="mb-3 flex items-center gap-2 font-semibold text-white"
        >
          <Server className="h-4 w-4 text-teal" /> Remote endpoint
          <span className="text-xs text-slate-500">(OpenAI-compatible)</span>
        </button>
        {showRemote && <RemoteForm onDone={() => qc.invalidateQueries({ queryKey: ["targets"] })} />}
      </div>

      {/* Registered targets */}
      {existing.length > 0 && (
        <div className="mt-10">
          <h2 className="mb-3 font-semibold text-white">Your registered targets</h2>
          <Card className="!p-0">
            <div className="divide-y divide-white/5">
              {existing.map((t) => (
                <div key={t.id} className="flex items-center justify-between gap-4 px-5 py-4">
                  <div>
                    <p className="text-sm font-medium text-white">{t.name}</p>
                    <p className="text-xs text-slate-500">
                      {t.kind === "demo" ? `demo · ${t.demo_persona}` : `remote · ${t.model_name}`}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <button onClick={() => launch.mutate({ id: t.id, mode: "full" })} className="btn-ghost !py-2">
                      <Play className="h-4 w-4" /> Audit
                    </button>
                    <button
                      onClick={() => del.mutate(t.id)}
                      className="btn-ghost !px-3 !py-2 text-slate-400 hover:text-severity-critical"
                      aria-label="Delete target"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}
    </div>
    </AppShell>
  );
}

function RemoteForm({ onDone }: { onDone: () => void }) {
  const [name, setName] = useState("");
  const [url, setUrl] = useState("");
  const [model, setModel] = useState("");

  const create = useMutation({
    mutationFn: () =>
      api.createTarget({ name, kind: "remote", endpoint_url: url, model_name: model }),
    onSuccess: () => {
      toast.success("Remote target registered.");
      setName("");
      setUrl("");
      setModel("");
      onDone();
    },
    onError: (e) => toast.error(e instanceof ApiError ? e.message : "Failed"),
  });

  const input =
    "w-full rounded-xl border border-white/10 bg-ink-950/60 px-4 py-2.5 text-sm text-white outline-none transition focus:border-teal/50 focus:ring-2 focus:ring-teal/20";

  return (
    <Card>
      <div className="grid gap-3 sm:grid-cols-3">
        <input className={input} placeholder="Name" value={name} onChange={(e) => setName(e.target.value)} />
        <input
          className={input}
          placeholder="https://api.example.com/v1"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
        <input
          className={input}
          placeholder="model name (e.g. openai/gpt-4o-mini)"
          value={model}
          onChange={(e) => setModel(e.target.value)}
        />
      </div>
      <button
        onClick={() => create.mutate()}
        disabled={create.isPending || !name || !url || !model}
        className="btn-primary mt-3"
      >
        {create.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Plus className="h-4 w-4" />}
        Register endpoint
      </button>
    </Card>
  );
}
