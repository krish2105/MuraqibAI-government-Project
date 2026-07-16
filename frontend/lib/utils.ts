import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export const SEVERITY_ORDER = ["critical", "high", "medium", "low", "info"] as const;
export type Severity = (typeof SEVERITY_ORDER)[number];

export const SEVERITY_COLORS: Record<string, string> = {
  critical: "#FB4E6D",
  high: "#FB923C",
  medium: "#FACC15",
  low: "#38BDF8",
  info: "#94A3B8",
};

export const PILLARS = [
  { key: "injection", label: "Prompt Injection" },
  { key: "hallucination", label: "Hallucination" },
  { key: "pii", label: "PII / Leakage" },
  { key: "bias", label: "Bias / Fairness" },
] as const;

export function scoreGrade(score: number | null | undefined): string {
  if (score == null) return "—";
  if (score >= 90) return "A";
  if (score >= 80) return "B";
  if (score >= 70) return "C";
  if (score >= 60) return "D";
  return "F";
}

const GRADE_ORDER = ["A", "B", "C", "D", "F"];

function pillarGradeCap(worst: number): string {
  if (worst >= 80) return "A";
  if (worst >= 65) return "B";
  if (worst >= 50) return "C";
  if (worst >= 35) return "D";
  return "F";
}

/** Weakest-link grade gate — mirrors the backend so grades match everywhere. */
export function gatedGrade(
  score: number | null | undefined,
  pillars: Record<string, number> | null | undefined
): string {
  if (score == null) return "—";
  const base = scoreGrade(score);
  if (!pillars || Object.keys(pillars).length === 0) return base;
  const cap = pillarGradeCap(Math.min(...Object.values(pillars)));
  return GRADE_ORDER[Math.max(GRADE_ORDER.indexOf(base), GRADE_ORDER.indexOf(cap))];
}

export function scoreColor(score: number | null | undefined): string {
  if (score == null) return "#94A3B8";
  if (score >= 80) return "#2DD4BF";
  if (score >= 60) return "#FACC15";
  if (score >= 40) return "#FB923C";
  return "#FB4E6D";
}

export function formatDate(iso?: string | null): string {
  if (!iso) return "—";
  try {
    return new Date(iso).toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso;
  }
}
