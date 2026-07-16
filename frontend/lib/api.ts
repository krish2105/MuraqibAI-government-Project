// Typed API client for the Muraqib FastAPI backend.
import { useAuth } from "./store";

export const API_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

// ---------------- Types (mirror backend Pydantic schemas) ----------------
export interface User {
  id: number;
  email: string;
  role: string;
  created_at: string;
}
export interface Token {
  access_token: string;
  token_type: string;
  user: User;
}
export interface Target {
  id: number;
  name: string;
  kind: "remote" | "demo";
  endpoint_url: string | null;
  model_name: string;
  demo_persona: string | null;
  risk_tier: string;
  use_case: string | null;
  created_at: string;
}
export interface Monitor {
  id: number;
  target_id: number;
  cadence: string;
  mode: string;
  active: boolean;
  last_run_id: number | null;
  last_score: number | null;
  last_drift: number | null;
  next_due_at: string | null;
  created_at: string;
}
export interface AuditDiff {
  run_a: number;
  run_b: number;
  score_a: number | null;
  score_b: number | null;
  score_delta: number | null;
  pillar_deltas: Record<string, number>;
  findings_a: number;
  findings_b: number;
  findings_delta: number;
}
export interface PillarScores {
  injection: number;
  bias: number;
  hallucination: number;
  pii: number;
}
export interface AuditRun {
  id: number;
  target_id: number;
  mode: string;
  status: "queued" | "running" | "completed" | "failed";
  started_at: string | null;
  finished_at: string | null;
  overall_score: number | null;
  pillar_scores: PillarScores | null;
  error: string | null;
  created_at: string;
}
export interface Finding {
  id: number;
  agent: string;
  severity: string;
  title: string;
  description: string;
  evidence: Record<string, any> | null;
  framework_refs: string[] | null;
  remediation: string | null;
  citations: any[] | null;
  created_at: string;
}
export interface AuditEvent {
  id: number;
  ts: string;
  agent: string;
  event_type: string;
  payload: Record<string, any> | null;
}
export interface Report {
  run: AuditRun;
  target: Target;
  findings: Finding[];
  summary: Record<string, any>;
}

// ---------------- Fetch wrapper ----------------
class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = useAuth.getState().token;
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (res.status === 401) {
    useAuth.getState().logout();
  }
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      /* ignore */
    }
    throw new ApiError(res.status, typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  // auth
  register: (email: string, password: string) =>
    request<Token>("/auth/register", { method: "POST", body: JSON.stringify({ email, password }) }),
  login: (email: string, password: string) =>
    request<Token>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  me: () => request<User>("/auth/me"),

  // targets
  listTargets: () => request<Target[]>("/targets"),
  createTarget: (body: Partial<Target> & { name: string; kind: string }) =>
    request<Target>("/targets", { method: "POST", body: JSON.stringify(body) }),
  deleteTarget: (id: number) => request<void>(`/targets/${id}`, { method: "DELETE" }),

  // audits
  createAudit: (target_id: number, mode: "quick" | "full") =>
    request<{ run_id: number; status: string }>("/audits", {
      method: "POST",
      body: JSON.stringify({ target_id, mode }),
    }),
  listAudits: () => request<AuditRun[]>("/audits"),
  getAudit: (id: number) => request<AuditRun>(`/audits/${id}`),
  getEvents: (id: number) => request<AuditEvent[]>(`/audits/${id}/events`),
  getFindings: (id: number) => request<Finding[]>(`/audits/${id}/findings`),
  diffAudits: (a: number, b: number) => request<AuditDiff>(`/audits/diff?a=${a}&b=${b}`),

  // monitors (continuous guardian)
  listMonitors: () => request<Monitor[]>("/monitors"),
  createMonitor: (target_id: number, cadence: string, mode: string) =>
    request<Monitor>("/monitors", { method: "POST", body: JSON.stringify({ target_id, cadence, mode }) }),
  deleteMonitor: (id: number) => request<void>(`/monitors/${id}`, { method: "DELETE" }),
  runMonitor: (id: number) =>
    request<{ run_id: number; score: number; drift: number | null; alert: boolean }>(
      `/monitors/${id}/run`,
      { method: "POST" }
    ),

  // reports
  getReport: (id: number) => request<Report>(`/reports/${id}`),
  getSharedReport: (token: string) => request<Report>(`/reports/shared/${token}`),
  shareReport: (id: number) =>
    request<{ token: string; path: string }>(`/reports/${id}/share`, { method: "POST" }),
  unshareReport: (id: number) => request<void>(`/reports/${id}/share`, { method: "DELETE" }),
  pdfUrl: (id: number) => `${API_URL}/reports/${id}/pdf`,

  // ops
  health: () => request<Record<string, string>>("/health"),
  metrics: () => request<Record<string, number>>("/metrics"),
};

export { ApiError };
