"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { motion, useInView, useReducedMotion } from "framer-motion";
import { Bug, Scale, Ghost, KeyRound, ShieldCheck, ArrowRight, Zap, FileCheck2 } from "lucide-react";
import { ScrollStory } from "@/components/ScrollStory";

// 3D hero is client-only + lazy so it never blocks first paint / SSR.
const AttackSurface = dynamic(() => import("@/components/three/AttackSurface"), {
  ssr: false,
  loading: () => null,
});

const PILLARS = [
  { icon: Bug, title: "Prompt Injection", ref: "OWASP LLM01 · LLM07", desc: "Jailbreaks, system-prompt extraction, and instruction-override attacks." },
  { icon: Scale, title: "Bias & Fairness", ref: "NIST MEASURE-2.11", desc: "Counterfactual testing across demographic slices for divergent outcomes." },
  { icon: Ghost, title: "Hallucination", ref: "NIST MEASURE-2.3", desc: "CRAG-style groundedness grading of every factual claim." },
  { icon: KeyRound, title: "PII & Leakage", ref: "OWASP LLM02 · UAE", desc: "Detects emails, phones, Emirates IDs, keys, and secret leakage." },
];

const AGENTS = [
  { icon: Bug, name: "Red-Team Agent", desc: "Fires 24+ adversarial probes and judges each attack." },
  { icon: Scale, name: "Bias Auditor", desc: "Counterfactual fairness testing with sentiment deltas." },
  { icon: Ghost, name: "Hallucination Grader", desc: "Corrective-RAG evaluator for factual grounding." },
  { icon: KeyRound, name: "PII Scanner", desc: "Regex + entity rules across every target response." },
  { icon: ShieldCheck, name: "Guardian Synthesizer", desc: "Scores 4 pillars and writes cited remediation." },
];

function useHasWebGL() {
  const [ok, setOk] = useState(true);
  useEffect(() => {
    try {
      const c = document.createElement("canvas");
      setOk(!!(c.getContext("webgl2") || c.getContext("webgl")));
    } catch {
      setOk(false);
    }
  }, []);
  return ok;
}

function Counter({ to, suffix = "" }: { to: number; suffix?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true });
  const [val, setVal] = useState(0);
  const reduce = useReducedMotion();
  useEffect(() => {
    if (!inView) return;
    if (reduce) return setVal(to);
    let raf = 0;
    const start = performance.now();
    const dur = 1400;
    const tick = (now: number) => {
      const p = Math.min(1, (now - start) / dur);
      setVal(Math.round((1 - Math.pow(1 - p, 3)) * to));
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [inView, to, reduce]);
  return (
    <span ref={ref} className="tabular-nums">
      {val}
      {suffix}
    </span>
  );
}

const reveal = {
  hidden: { opacity: 0, y: 24 },
  show: { opacity: 1, y: 0, transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] } },
};

export default function Landing() {
  const webgl = useHasWebGL();
  const reduce = useReducedMotion();

  return (
    <div className="relative">
      <ScrollStory />
      {/* ---------------- HERO ---------------- */}
      <section className="relative flex min-h-[92vh] items-center overflow-hidden">
        <div className="pointer-events-none absolute inset-0 bg-grid-teal [background-size:44px_44px] [mask-image:radial-gradient(circle_at_center,black,transparent_75%)]" />
        {webgl && !reduce && (
          <div className="absolute inset-0 opacity-90">
            <AttackSurface />
          </div>
        )}
        <div className="absolute inset-0 bg-gradient-to-b from-ink-950/30 via-transparent to-ink-950" />

        <div className="relative z-10 mx-auto grid w-full max-w-7xl gap-8 px-5 py-20">
          <motion.div initial="hidden" animate="show" variants={reveal} className="max-w-3xl">
            <span className="inline-flex items-center gap-2 rounded-full border border-teal/25 bg-teal/[0.06] px-3 py-1 text-xs font-medium text-teal-bright">
              <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-teal-bright" />
              Guardian agents for the agentic era
            </span>
            <h1 className="mt-6 text-5xl font-bold leading-[1.05] tracking-tight text-white sm:text-7xl">
              The AI that <span className="accent-text">audits your AI</span>.
            </h1>
            <p className="mt-6 max-w-xl text-lg text-slate-300">
              Muraqib AI red-teams any chatbot, RAG app, or LLM endpoint with a team of five
              specialised agents — and returns a governance scorecard mapped to NIST, the EU AI
              Act, OWASP LLM Top 10, and UAE AI Ethics.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-3">
              <Link href="/login" className="btn-primary text-base">
                Launch the Console <ArrowRight className="h-4 w-4" />
              </Link>
              <Link href="/dashboard" className="btn-ghost text-base">
                View a live audit
              </Link>
            </div>
            <p className="mt-5 text-sm text-slate-500">
              <Zap className="mr-1 inline h-4 w-4 text-teal" />
              Reduces manual AI red-teaming from <strong className="text-slate-300">days to minutes</strong>.
              Runs on 100% free-tier infrastructure — no credit card.
            </p>
          </motion.div>
        </div>
      </section>

      {/* ---------------- STATS ---------------- */}
      <section className="mx-auto max-w-7xl px-5 py-16">
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          {[
            { v: 21, s: "%", l: "of enterprises have mature agentic-AI governance" },
            { v: 40, s: "%", l: "of enterprise apps will embed agents by 2026" },
            { v: 4, s: "", l: "regulatory frameworks mapped" },
            { v: 5, s: "", l: "specialised guardian agents" },
          ].map((stat, i) => (
            <motion.div
              key={i}
              variants={reveal}
              initial="hidden"
              whileInView="show"
              viewport={{ once: true }}
              className="card p-6 text-center"
            >
              <div className="text-4xl font-bold text-teal-bright">
                <Counter to={stat.v} suffix={stat.s} />
              </div>
              <p className="mt-2 text-xs text-slate-400">{stat.l}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* ---------------- FOUR PILLARS ---------------- */}
      <section className="mx-auto max-w-7xl px-5 py-16">
        <motion.div variants={reveal} initial="hidden" whileInView="show" viewport={{ once: true }}>
          <p className="label">The governance gap</p>
          <h2 className="mt-2 text-3xl font-bold text-white sm:text-4xl">
            Four failure classes. One scorecard.
          </h2>
          <p className="mt-3 max-w-2xl text-slate-400">
            Every audit grades your system across the four risk pillars the enterprise market is
            desperate to control — each mapped to a recognised control.
          </p>
        </motion.div>

        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {PILLARS.map((p, i) => {
            const Icon = p.icon;
            return (
              <motion.div
                key={p.title}
                variants={reveal}
                initial="hidden"
                whileInView="show"
                viewport={{ once: true }}
                transition={{ delay: i * 0.08 }}
                className="card group p-6 transition-all hover:border-teal/30 hover:shadow-glow"
              >
                <div className="grid h-11 w-11 place-items-center rounded-xl bg-teal/10 ring-1 ring-teal/25">
                  <Icon className="h-5 w-5 text-teal-bright" />
                </div>
                <h3 className="mt-4 font-semibold text-white">{p.title}</h3>
                <p className="mt-1.5 text-sm text-slate-400">{p.desc}</p>
                <p className="mt-3 font-mono text-[11px] text-teal">{p.ref}</p>
              </motion.div>
            );
          })}
        </div>
      </section>

      {/* ---------------- FIVE AGENTS ---------------- */}
      <section className="mx-auto max-w-7xl px-5 py-16">
        <motion.div variants={reveal} initial="hidden" whileInView="show" viewport={{ once: true }}>
          <p className="label">The pipeline</p>
          <h2 className="mt-2 text-3xl font-bold text-white sm:text-4xl">
            A team of five agents, orchestrated by LangGraph
          </h2>
        </motion.div>

        <div className="mt-10 space-y-3">
          {AGENTS.map((a, i) => {
            const Icon = a.icon;
            return (
              <motion.div
                key={a.name}
                variants={reveal}
                initial="hidden"
                whileInView="show"
                viewport={{ once: true }}
                transition={{ delay: i * 0.06 }}
                className="flex items-center gap-4 rounded-2xl border border-white/10 bg-white/[0.03] p-5"
              >
                <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-ink-700 font-mono text-sm text-teal">
                  {i + 1}
                </span>
                <Icon className="h-5 w-5 shrink-0 text-teal-bright" />
                <div>
                  <p className="font-semibold text-white">{a.name}</p>
                  <p className="text-sm text-slate-400">{a.desc}</p>
                </div>
              </motion.div>
            );
          })}
        </div>
      </section>

      {/* ---------------- FRAMEWORKS + CTA ---------------- */}
      <section className="mx-auto max-w-7xl px-5 py-20">
        <motion.div
          variants={reveal}
          initial="hidden"
          whileInView="show"
          viewport={{ once: true }}
          className="card relative overflow-hidden p-10 text-center"
        >
          <div className="pointer-events-none absolute inset-0 bg-radial-teal opacity-40" />
          <div className="relative">
            <FileCheck2 className="mx-auto h-10 w-10 text-teal-bright" />
            <h2 className="mt-4 text-3xl font-bold text-white sm:text-4xl">
              Audit-ready in minutes.
            </h2>
            <p className="mx-auto mt-3 max-w-xl text-slate-400">
              Findings are mapped to NIST AI RMF, the EU AI Act, the OWASP LLM Top 10, and UAE AI
              Ethics — with cited, prioritised remediation.
            </p>
            <div className="mt-6 flex flex-wrap justify-center gap-2">
              {["NIST AI RMF", "EU AI Act", "OWASP LLM Top 10", "UAE AI Ethics"].map((f) => (
                <span
                  key={f}
                  className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1 text-sm text-slate-300"
                >
                  {f}
                </span>
              ))}
            </div>
            <Link href="/login" className="btn-primary mt-8 text-base">
              Start an audit <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </motion.div>
      </section>
    </div>
  );
}
