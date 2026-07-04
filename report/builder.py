"""
Markdown report builder.
Assembles a structured report from Pydantic models — no LLM call happens here.

To add a new output format (PDF, Word, HTML):
  1. Create report/<format>_builder.py
  2. Accept the same signature as build_markdown_report()
  3. Call it from main.py's save_report()
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from models.schemas import (
    AnalysisReportModel,
    CompetitorList,
    CompetitorScore,
    SWOTReport,
)

# Arabic section headers
_H = {
    "title":         "# تحليل المنافسين",
    "exec_summary":  "# ملخص تنفيذي",
    "market":        "# نظرة عامة على السوق",
    "profiles":      "# ملفات المنافسين",
    "scores":        "## جدول التقييم",
    "swot":          "# تحليل SWOT",
    "comparison":    "# مصفوفة المقارنة",
    "opportunities": "# الفرص",
    "threats":       "# التهديدات",
    "gaps":          "# الفجوات السوقية",
    "strategy":      "# التوصيات الاستراتيجية",
    "sources":       "# المصادر",
}

_SCORE_LABELS = {
    "market_presence":      "الحضور السوقي",
    "website_quality":      "جودة الموقع",
    "product_diversity":    "تنوع المنتجات",
    "customer_trust":       "ثقة العملاء",
    "content_activity":     "النشاط الرقمي",
    "pricing_transparency": "وضوح التسعير",
}


def build_markdown_report(
    topic: str,
    competitors: CompetitorList,
    analysis: AnalysisReportModel,
    swot_report: Optional[SWOTReport],
    scores: list[CompetitorScore],
    strategy_text: str,
    generated_at: Optional[datetime] = None,
) -> str:
    """
    Render a full Markdown report from structured data.
    All formatting lives here — swap this function to change the output format.
    """
    ts = (generated_at or datetime.now()).strftime("%Y-%m-%d %H:%M (توقيت القاهرة)")
    lines: list[str] = []

    def add(text: str = "") -> None:
        lines.append(text)

    # ── Document header ──────────────────────────────────────────────────────
    add(f"{_H['title']}: {topic}")
    add(f"*{ts}*")
    add("---")
    add()

    # ── Executive Summary: overview + top recommendations ────────────────────
    # Distinct from Market Overview — shows the "what" and the "so what"
    add(_H["exec_summary"])
    add(analysis.market_overview)
    if analysis.recommendations:
        add()
        add("**أبرز التوصيات:**")
        for rec in analysis.recommendations[:3]:
            add(f"- {rec}")
    add()

    # ── Market Overview: patterns and gaps ───────────────────────────────────
    # Distinct from Executive Summary — shows the detailed landscape
    add(_H["market"])
    if analysis.common_patterns:
        add("**الأنماط الشائعة:**")
        for p in analysis.common_patterns:
            add(f"- {p}")
        add()
    if analysis.market_gaps:
        add(_H["gaps"])
        for g in analysis.market_gaps:
            add(f"- {g}")
    add()

    # ── Competitor Profiles ──────────────────────────────────────��────────────
    add(_H["profiles"])
    for c in competitors.competitors:
        add(f"\n### {c.name}")
        if c.website:
            add(f"**الموقع:** [{c.website}]({c.website})")
        if c.description:
            add(f"**الوصف:** {c.description}")
        if c.target_audience:
            add(f"**الجمهور المستهدف:** {c.target_audience}")
        if c.products_or_services:
            add("**المنتجات / الخدمات:**")
            for p in c.products_or_services:
                add(f"  - {p}")
        if c.pricing_info:
            add(f"**التسعير:** {c.pricing_info}")
        if c.unique_selling_points:
            add("**نقاط التميز:**")
            for usp in c.unique_selling_points:
                add(f"  - {usp}")
        if c.social_links:
            add("**وسائل التواصل:**")
            for link in c.social_links:
                add(f"  - {link}")
        if c.notes:
            add(f"**ملاحظات:** {c.notes}")
    add()

    # ── Scoring table ─────────────────────────────────────────────────────────
    if scores:
        add(_H["scores"])
        add(_build_scores_table(scores))
        add()

    # ── SWOT analyses ─────────────────────────────────────────────────────────
    if swot_report and swot_report.analyses:
        add(_H["swot"])
        for swot in swot_report.analyses:
            add(f"\n### {swot.subject}")
            if swot.strengths:
                add("**نقاط القوة ✅**")
                for s in swot.strengths:
                    add(f"  - {s}")
            if swot.weaknesses:
                add("**نقاط الضعف ❌**")
                for w in swot.weaknesses:
                    add(f"  - {w}")
            if swot.opportunities:
                add("**الفرص 🚀**")
                for o in swot.opportunities:
                    add(f"  - {o}")
            if swot.threats:
                add("**التهديدات ⚠️**")
                for t in swot.threats:
                    add(f"  - {t}")
        add()

    # ── Comparison matrix ─────────────────────────────────────────────────────
    add(_H["comparison"])
    add(_build_comparison_table(competitors))
    add()

    # ── Opportunities ─────────────────────────────────────────────────────────
    if analysis.opportunities:
        add(_H["opportunities"])
        for o in analysis.opportunities:
            add(f"- {o}")
        add()

    # ── Threats ───────────────────────────────────��───────────────────────────
    if analysis.threats:
        add(_H["threats"])
        for t in analysis.threats:
            add(f"- {t}")
        add()

    # ── Strategic Recommendations (LLM-generated Arabic text) ─────────────────
    add(_H["strategy"])
    add(strategy_text)
    add()

    # ── Sources ───────────────────────────────────────────────────────────────
    sources = _collect_sources(competitors)
    if sources:
        add(_H["sources"])
        for i, src in enumerate(sources, 1):
            add(f"{i}. {src}")
        add()

    return "\n".join(lines)


# ── Private helpers ───────────────────────────────────────────────────────────

def _build_scores_table(scores: list[CompetitorScore]) -> str:
    cols = list(_SCORE_LABELS.values())
    header = "| المنافس | " + " | ".join(cols) + " | المجموع / 60 |"
    sep = "|" + "|".join(["---"] * (len(cols) + 2)) + "|"
    rows = [header, sep]
    for s in scores:
        vals = [
            str(s.market_presence), str(s.website_quality), str(s.product_diversity),
            str(s.customer_trust), str(s.content_activity), str(s.pricing_transparency),
        ]
        rows.append(f"| {s.competitor_name} | " + " | ".join(vals) + f" | **{s.total}** |")
    return "\n".join(rows)


def _build_comparison_table(competitors: CompetitorList) -> str:
    header = "| المنافس | الموقع | المنتجات / الخدمات | الجمهور | التسعير | وسائل التواصل |"
    sep = "|---|---|---|---|---|---|"
    rows = [header, sep]
    for c in competitors.competitors:
        products = ", ".join((c.products_or_services or [])[:3]) or "—"
        social = f"{len(c.social_links)} حساب" if c.social_links else "—"
        website = f"[رابط]({c.website})" if c.website else "—"
        rows.append(
            f"| {c.name} | {website} | {products} | "
            f"{c.target_audience or '—'} | {c.pricing_info or '—'} | {social} |"
        )
    return "\n".join(rows)


def _collect_sources(competitors: CompetitorList) -> list[str]:
    seen: set[str] = set()
    sources: list[str] = []
    for c in competitors.competitors:
        for src in c.sources:
            if src and src not in seen:
                seen.add(src)
                sources.append(src)
    return sources
