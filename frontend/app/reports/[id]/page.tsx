"use client";

import { useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Download, Share2, Check, Copy, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { api, API_URL } from "@/lib/api";
import { useAuth } from "@/lib/store";
import { useRequireAuth } from "@/lib/hooks";
import { AppShell } from "@/components/AppShell";
import { Skeleton } from "@/components/ui";
import { ReportView } from "@/components/report/ReportView";

export default function ReportPage() {
  const { ready } = useRequireAuth();
  const params = useParams();
  const id = Number(params.id);
  const token = useAuth((s) => s.token);
  const [shareUrl, setShareUrl] = useState<string | null>(null);
  const [sharing, setSharing] = useState(false);
  const [copied, setCopied] = useState(false);
  const [downloading, setDownloading] = useState(false);

  async function downloadPdf() {
    setDownloading(true);
    try {
      const res = await fetch(`${API_URL}/reports/${id}/pdf`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) throw new Error();
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `muraqib-report-${id}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      toast.error("Couldn’t generate the PDF.");
    } finally {
      setDownloading(false);
    }
  }

  const report = useQuery({
    queryKey: ["report", id],
    queryFn: () => api.getReport(id),
    enabled: ready && !!id,
  });

  async function share() {
    setSharing(true);
    try {
      const res = await api.shareReport(id);
      const url = `${window.location.origin}/shared/${res.token}`;
      setShareUrl(url);
      await navigator.clipboard.writeText(url).catch(() => {});
      setCopied(true);
      toast.success("Share link created & copied.");
    } catch {
      toast.error("Couldn’t create share link.");
    } finally {
      setSharing(false);
    }
  }

  if (!ready || report.isLoading) {
    return (
      <AppShell>
        <div className="mx-auto max-w-6xl px-5 py-10">
          <Skeleton className="h-96 w-full" />
        </div>
      </AppShell>
    );
  }
  if (report.isError || !report.data) {
    return (
      <AppShell>
        <div className="mx-auto max-w-6xl px-5 py-20 text-center text-slate-400">Report not found.</div>
      </AppShell>
    );
  }

  const actions = (
    <>
      <Link href="/dashboard" className="btn-ghost !py-2">
        <ArrowLeft className="h-4 w-4" /> Dashboard
      </Link>
      <div className="flex items-center gap-2">
        {shareUrl && (
          <button
            onClick={() => {
              navigator.clipboard.writeText(shareUrl).catch(() => {});
              setCopied(true);
              toast.success("Copied.");
            }}
            className="btn-ghost !py-2 max-w-[220px] truncate"
            title={shareUrl}
          >
            {copied ? <Check className="h-4 w-4 text-teal" /> : <Copy className="h-4 w-4" />}
            <span className="truncate text-xs">{shareUrl.replace(/^https?:\/\//, "")}</span>
          </button>
        )}
        <button onClick={share} disabled={sharing} className="btn-ghost !py-2">
          {sharing ? <Loader2 className="h-4 w-4 animate-spin" /> : <Share2 className="h-4 w-4" />} Share
        </button>
        <button onClick={downloadPdf} disabled={downloading} className="btn-primary">
          {downloading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />} Export PDF
        </button>
      </div>
    </>
  );

  return (
    <AppShell>
      <ReportView report={report.data} actions={actions} />
    </AppShell>
  );
}
