"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { ShieldCheck, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/store";

export default function LoginPage() {
  const router = useRouter();
  const setAuth = useAuth((s) => s.setAuth);
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("demo@muraqib.ai");
  const [password, setPassword] = useState("demo1234");
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const res = mode === "login" ? await api.login(email, password) : await api.register(email, password);
      setAuth(res.access_token, res.user);
      toast.success(mode === "login" ? "Welcome back." : "Account created.");
      router.push("/dashboard");
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : "Something went wrong";
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="relative grid min-h-[85vh] place-items-center px-5">
      <div className="pointer-events-none absolute inset-0 bg-radial-teal opacity-30" />
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="card relative w-full max-w-md p-8"
      >
        <div className="mb-6 flex items-center gap-3">
          <span className="grid h-11 w-11 place-items-center rounded-xl bg-teal/15 ring-1 ring-teal/30">
            <ShieldCheck className="h-6 w-6 text-teal-bright" />
          </span>
          <div>
            <h1 className="text-xl font-bold text-white">
              {mode === "login" ? "Sign in to Muraqib" : "Create your account"}
            </h1>
            <p className="text-sm text-slate-400">Governance command center</p>
          </div>
        </div>

        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="label mb-1.5 block" htmlFor="email">
              Email
            </label>
            <input
              id="email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-xl border border-white/10 bg-ink-950/60 px-4 py-2.5 text-sm text-white outline-none transition focus:border-teal/50 focus:ring-2 focus:ring-teal/20"
            />
          </div>
          <div>
            <label className="label mb-1.5 block" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-xl border border-white/10 bg-ink-950/60 px-4 py-2.5 text-sm text-white outline-none transition focus:border-teal/50 focus:ring-2 focus:ring-teal/20"
            />
          </div>

          <button type="submit" disabled={loading} className="btn-primary w-full">
            {loading && <Loader2 className="h-4 w-4 animate-spin" />}
            {mode === "login" ? "Sign in" : "Create account"}
          </button>
        </form>

        <div className="mt-5 flex items-center justify-between text-sm">
          <button
            onClick={() => setMode((m) => (m === "login" ? "register" : "login"))}
            className="text-teal-bright hover:underline"
          >
            {mode === "login" ? "Need an account?" : "Have an account? Sign in"}
          </button>
          <span className="text-slate-500">demo@muraqib.ai / demo1234</span>
        </div>
      </motion.div>
    </div>
  );
}
