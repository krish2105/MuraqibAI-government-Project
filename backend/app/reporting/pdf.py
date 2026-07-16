"""Server-side PDF generation for governance scorecards (ReportLab — pure Python, free)."""
from __future__ import annotations

from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

_TEAL = colors.HexColor("#0E8577")
_INK = colors.HexColor("#0A0E14")
_SEV = {
    "critical": colors.HexColor("#C0392B"),
    "high": colors.HexColor("#D35400"),
    "medium": colors.HexColor("#B7950B"),
    "low": colors.HexColor("#2471A3"),
    "info": colors.HexColor("#566573"),
}


def _grade_from(summary: dict, run: dict) -> str:
    return summary.get("grade") or "—"


def build_report_pdf(report: dict[str, Any]) -> bytes:
    """Render a Muraqib governance scorecard to PDF bytes."""
    run = report.get("run", {})
    target = report.get("target", {})
    summary = report.get("summary", {})
    findings = report.get("findings", [])

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=16 * mm,
        title=f"Muraqib Governance Report — {target.get('name', '')}",
    )
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Heading1"], textColor=_INK, fontSize=20, spaceAfter=2)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], textColor=_TEAL, fontSize=13, spaceBefore=10)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=9.5, leading=13, alignment=TA_LEFT)
    small = ParagraphStyle("small", parent=styles["BodyText"], fontSize=8, textColor=colors.grey)

    el: list = []
    el.append(Paragraph("Muraqib AI — Governance Scorecard", h1))
    el.append(Paragraph("Guardian audit · framework-mapped remediation", small))
    el.append(HRFlowable(width="100%", thickness=1, color=_TEAL, spaceBefore=6, spaceAfter=10))

    # Header block
    score = summary.get("overall_score", run.get("overall_score"))
    grade = _grade_from(summary, run)
    el.append(Paragraph(f"<b>{target.get('name', 'Target')}</b>", styles["Heading2"]))
    kind = target.get("kind")
    detail = f"{target.get('demo_persona') or target.get('model_name') or ''}"
    el.append(Paragraph(f"{kind} · {detail} · {run.get('mode', '')} audit", small))
    el.append(Spacer(1, 6))
    el.append(Paragraph(
        f"<b>Overall score:</b> {round(score) if score is not None else '—'}/100 "
        f"&nbsp;&nbsp; <b>Grade:</b> {grade} "
        f"&nbsp;&nbsp; <b>Findings:</b> {summary.get('total_findings', len(findings))}",
        body,
    ))

    if summary.get("executive_summary"):
        el.append(Paragraph("Executive summary", h2))
        el.append(Paragraph(str(summary["executive_summary"]), body))

    # Pillar scores table
    pillars = summary.get("pillar_scores") or run.get("pillar_scores") or {}
    if pillars:
        el.append(Paragraph("Pillar scores", h2))
        rows = [["Pillar", "Score"]] + [[k.title(), f"{round(v)}"] for k, v in pillars.items()]
        t = Table(rows, colWidths=[80 * mm, 30 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), _INK),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DBDB")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F6F7")]),
        ]))
        el.append(t)

    # Compliance readiness
    comp = summary.get("compliance")
    if comp and comp.get("frameworks"):
        el.append(Paragraph("Compliance readiness", h2))
        rows = [["Framework", "Readiness", "Status"]]
        for fw in comp["frameworks"].values():
            rows.append([fw["label"], f"{round(fw['readiness'])}%", fw["status"].replace("_", " ")])
        t = Table(rows, colWidths=[80 * mm, 30 * mm, 30 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), _INK),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DBDB")),
        ]))
        el.append(t)

    # Findings
    el.append(Paragraph("Findings", h2))
    if not findings:
        el.append(Paragraph("No issues detected — clean audit.", body))
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
    for f in sorted(findings, key=lambda x: order.get(x.get("severity"), 5)):
        sev = f.get("severity", "info")
        refs = ", ".join(f.get("framework_refs") or [])
        el.append(Paragraph(
            f'<font color="{_SEV.get(sev, _SEV["info"]).hexval()}"><b>[{sev.upper()}]</b></font> '
            f'<b>{_esc(f.get("title", ""))}</b>',
            body,
        ))
        el.append(Paragraph(_esc(f.get("description", "")), small))
        if refs:
            el.append(Paragraph(f"Frameworks: {_esc(refs)}", small))
        if f.get("remediation"):
            el.append(Paragraph(f"Remediation: {_esc(f['remediation'])}", small))
        el.append(Spacer(1, 5))

    el.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey, spaceBefore=8, spaceAfter=4))
    el.append(Paragraph(
        "Generated by Muraqib AI. Readiness figures are posture indicators, not legal "
        "determinations. Mapped to NIST AI RMF, EU AI Act, OWASP LLM Top 10, ISO/IEC 42001, "
        "MITRE ATLAS, UAE AI Ethics, Singapore AI Verify, and the Colorado AI Act.",
        small,
    ))

    doc.build(el)
    return buf.getvalue()


def _esc(text: str) -> str:
    return (
        str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )
