"use client";

import {
  Bar,
  BarChart,
  Cell,
  Line,
  LineChart,
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { motion } from "framer-motion";
import { PILLARS, scoreColor, SEVERITY_COLORS } from "@/lib/utils";
import type { PillarScores } from "@/lib/api";

// ---------------- Big governance gauge (0-100) ----------------
export function GovernanceGauge({ score, size = 220 }: { score: number; size?: number }) {
  const clamped = Math.max(0, Math.min(100, score));
  const radius = size / 2 - 14;
  const circ = 2 * Math.PI * radius;
  const dash = (clamped / 100) * circ;
  const color = scoreColor(clamped);

  return (
    <div className="relative grid place-items-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="rgba(255,255,255,0.07)"
          strokeWidth={12}
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={12}
          strokeLinecap="round"
          strokeDasharray={circ}
          initial={{ strokeDashoffset: circ }}
          animate={{ strokeDashoffset: circ - dash }}
          transition={{ duration: 1.4, ease: "easeOut" }}
          style={{ filter: `drop-shadow(0 0 10px ${color}88)` }}
        />
      </svg>
      <div className="absolute grid place-items-center text-center">
        <motion.span
          className="text-5xl font-bold tabular-nums"
          style={{ color }}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          {Math.round(clamped)}
        </motion.span>
        <span className="label mt-1">/ 100 score</span>
      </div>
    </div>
  );
}

// ---------------- Pillar radar ----------------
export function PillarRadar({ pillars }: { pillars: PillarScores | null }) {
  const data = PILLARS.map((p) => ({
    pillar: p.label,
    score: pillars ? (pillars as any)[p.key] ?? 0 : 0,
  }));
  return (
    <ResponsiveContainer width="100%" height={260}>
      <RadarChart data={data} outerRadius="72%">
        <PolarGrid stroke="rgba(255,255,255,0.12)" />
        <PolarAngleAxis dataKey="pillar" tick={{ fill: "#94a3b8", fontSize: 11 }} />
        <Radar
          dataKey="score"
          stroke="#2DD4BF"
          fill="#2DD4BF"
          fillOpacity={0.35}
          isAnimationActive
        />
        <Tooltip
          contentStyle={{
            background: "rgba(15,20,28,0.95)",
            border: "1px solid rgba(255,255,255,0.1)",
            borderRadius: 12,
            color: "#e2e8f0",
          }}
        />
      </RadarChart>
    </ResponsiveContainer>
  );
}

// ---------------- Score trend line ----------------
export function TrendLine({ data }: { data: { name: string; score: number }[] }) {
  return (
    <ResponsiveContainer width="100%" height={220}>
      <LineChart data={data} margin={{ top: 10, right: 12, left: -18, bottom: 0 }}>
        <XAxis dataKey="name" tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
        <YAxis domain={[0, 100]} tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
        <Tooltip
          contentStyle={{
            background: "rgba(15,20,28,0.95)",
            border: "1px solid rgba(255,255,255,0.1)",
            borderRadius: 12,
            color: "#e2e8f0",
          }}
        />
        <Line
          type="monotone"
          dataKey="score"
          stroke="#14F1D9"
          strokeWidth={2.5}
          dot={{ r: 3, fill: "#14F1D9" }}
          activeDot={{ r: 5 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}

// ---------------- Severity bar ----------------
export function SeverityBar({ counts }: { counts: Record<string, number> }) {
  const data = ["critical", "high", "medium", "low", "info"]
    .map((s) => ({ severity: s, count: counts[s] || 0 }))
    .filter((d) => d.count > 0);
  if (data.length === 0) return null;
  return (
    <ResponsiveContainer width="100%" height={200}>
      <BarChart data={data} margin={{ top: 10, right: 12, left: -20, bottom: 0 }}>
        <XAxis dataKey="severity" tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
        <YAxis allowDecimals={false} tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
        <Tooltip
          cursor={{ fill: "rgba(255,255,255,0.04)" }}
          contentStyle={{
            background: "rgba(15,20,28,0.95)",
            border: "1px solid rgba(255,255,255,0.1)",
            borderRadius: 12,
            color: "#e2e8f0",
          }}
        />
        <Bar dataKey="count" radius={[6, 6, 0, 0]}>
          {data.map((d) => (
            <Cell key={d.severity} fill={SEVERITY_COLORS[d.severity]} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
