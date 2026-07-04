"""
All Pydantic data models used across the pipeline.

Agents produce these models as structured output.
The scoring and report modules consume them.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


# ── Source tracking ───────────────────────────────────────────────────────────

class SourceRecord(BaseModel):
    """Tracks where a specific piece of data came from."""
    url: str
    title: Optional[str] = None
    retrieved_at: datetime = Field(default_factory=datetime.utcnow)


# ── Competitor data ───────────────────────────────────────────────────────────

class CompetitorModel(BaseModel):
    """Flat competitor profile produced by the Research and Verification agents."""

    name: str = Field(description="The competitor's name or brand name")
    website: Optional[str] = Field(default=None, description="Official website URL")
    description: Optional[str] = Field(default=None, description="Short description from search results")
    products_or_services: Optional[List[str]] = Field(
        default=None, description="Main products or services offered"
    )
    target_audience: Optional[str] = Field(
        default=None, description="Target audience if clear from sources"
    )
    pricing_info: Optional[str] = Field(
        default=None, description="Any pricing information found"
    )
    unique_selling_points: Optional[List[str]] = Field(
        default=None, description="Key differentiators vs. other competitors"
    )
    social_links: Optional[List[str]] = Field(
        default=None, description="Social media profile URLs"
    )
    sources: List[str] = Field(default_factory=list, description="Source URLs used")
    notes: Optional[str] = Field(
        default=None, description="Source-based notes, e.g. 'ships internationally'"
    )


class CompetitorList(BaseModel):
    competitors: List[CompetitorModel] = Field(description="Researched competitors")


# ── Analysis models ───────────────────────────────────────────────────────────

class AnalysisReportModel(BaseModel):
    """Market analysis produced by the Analysis Agent."""

    market_overview: str = Field(
        description="2-3 sentence overview of the competitive landscape"
    )
    common_patterns: List[str] = Field(
        description="Themes or tactics shared across most competitors"
    )
    market_gaps: List[str] = Field(
        description="Unmet customer needs or missing offerings"
    )
    opportunities: List[str] = Field(
        description="Opportunities the merchant can exploit"
    )
    threats: List[str] = Field(
        default_factory=list, description="Market-level threats to watch"
    )
    recommendations: List[str] = Field(
        description="Top 3-5 actionable recommendations"
    )


# ── SWOT ──────────────────────────────────────────────────────────────────────

class SWOTAnalysis(BaseModel):
    """SWOT for a single competitor."""

    subject: str = Field(description="Competitor name")
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    opportunities: List[str] = Field(default_factory=list)
    threats: List[str] = Field(default_factory=list)


class SWOTReport(BaseModel):
    """Container for all per-competitor SWOT analyses."""
    analyses: List[SWOTAnalysis] = Field(
        description="One SWOTAnalysis per competitor"
    )


# ── Scoring ───────────────────────────────────────────────────────────────────

class CompetitorScore(BaseModel):
    """Deterministic score computed by scoring/scorer.py — no LLM involved."""

    competitor_name: str
    market_presence: int = Field(default=0, ge=0, le=10)
    website_quality: int = Field(default=0, ge=0, le=10)
    product_diversity: int = Field(default=0, ge=0, le=10)
    customer_trust: int = Field(default=0, ge=0, le=10)
    content_activity: int = Field(default=0, ge=0, le=10)
    pricing_transparency: int = Field(default=0, ge=0, le=10)

    @property
    def total(self) -> int:
        return (
            self.market_presence + self.website_quality + self.product_diversity
            + self.customer_trust + self.content_activity + self.pricing_transparency
        )

    @property
    def average(self) -> float:
        return round(self.total / 6, 1)
