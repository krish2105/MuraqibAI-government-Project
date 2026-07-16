import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import { Providers } from "@/lib/providers";
import { SmoothScroll } from "@/components/SmoothScroll";
import { Nav } from "@/components/Nav";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter", display: "swap" });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-mono", display: "swap" });

export const metadata: Metadata = {
  title: "Muraqib AI — AI Governance & Guardian Platform",
  description:
    "Muraqib AI audits other AI systems for prompt-injection, bias, hallucination, and PII leakage — producing an audit-ready governance scorecard mapped to NIST, EU AI Act, OWASP LLM Top 10, and UAE AI Ethics.",
  keywords: ["AI governance", "AI safety", "guardian agent", "red teaming", "LLM security"],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} ${mono.variable}`}>
      <body className="font-sans">
        <Providers>
          <SmoothScroll />
          <Nav />
          <main className="min-h-screen">{children}</main>
          <footer className="border-t border-white/5 py-8 text-center text-xs text-slate-500">
            <p>
              Muraqib AI <span className="text-slate-600">(مراقب — “the one who watches”)</span> ·
              Guardian agents for the agentic era · Built on 100% free-tier infrastructure.
            </p>
          </footer>
        </Providers>
      </body>
    </html>
  );
}
