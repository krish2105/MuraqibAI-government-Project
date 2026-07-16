"use client";

import { useParams } from "next/navigation";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { ShieldCheck } from "lucide-react";
import { api } from "@/lib/api";
import { Skeleton } from "@/components/ui";
import { ReportView } from "@/components/report/ReportView";

/** Public, read-only shared report — no auth, no app shell. */
export default function SharedReportPage() {
  const params = useParams();
  const token = String(params.token);

  const report = useQuery({
    queryKey: ["shared", token],
    queryFn: () => api.getSharedReport(token),
    enabled: !!token,
    retry: false,
  });

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-40 border-b border-white/5 bg-ink-900/70 backdrop-blur-xl">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-3">
          <Link href="/" className="flex items-center gap-2">
            <span className="grid h-8 w-8 place-items-center rounded-lg bg-teal/15 ring-1 ring-teal/30">
              <ShieldCheck className="h-4 w-4 text-teal-bright" />
            </span>
            <span className="font-bold text-white">
              Muraqib<span className="text-teal">.</span>AI
            </span>
          </Link>
          <span className="rounded-full bg-white/[0.06] px-3 py-1 text-xs text-slate-400">
            Shared governance report · read-only
          </span>
        </div>
      </header>

      {report.isLoading ? (
        <div className="mx-auto max-w-6xl px-5 py-10">
          <Skeleton className="h-96 w-full" />
        </div>
      ) : report.isError || !report.data ? (
        <div className="mx-auto max-w-6xl px-5 py-24 text-center">
          <p className="text-lg font-semibold text-white">This report link is not available.</p>
          <p className="mt-2 text-sm text-slate-400">
            It may have been revoked by the owner.{" "}
            <Link href="/" className="text-teal-bright hover:underline">
              Go to Muraqib AI
            </Link>
          </p>
        </div>
      ) : (
        <ReportView report={report.data} />
      )}
    </div>
  );
}
