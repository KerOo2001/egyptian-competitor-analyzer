"""
Deterministic competitor scoring.
All scores are computed by Python business logic — no LLM call is made here.
"""

import logging

from models.schemas import CompetitorList, CompetitorModel, CompetitorScore

logger = logging.getLogger(__name__)

_PRODUCT_THRESHOLD = 5   # products count that earns full product_diversity score
_SOCIAL_THRESHOLD = 3    # social links count for full content_activity score


def score_competitor(competitor: CompetitorModel) -> CompetitorScore:
    """Compute a 6-dimension score for one competitor."""
    return CompetitorScore(
        competitor_name=competitor.name,
        market_presence=_score_market_presence(competitor),
        website_quality=_score_website(competitor),
        product_diversity=_score_product_diversity(competitor),
        customer_trust=_score_customer_trust(competitor),
        content_activity=_score_content_activity(competitor),
        pricing_transparency=_score_pricing_transparency(competitor),
    )


def score_all(competitors: CompetitorList) -> list[CompetitorScore]:
    """Score every competitor and return sorted list (highest total first)."""
    scores = [score_competitor(c) for c in competitors.competitors]
    scores.sort(key=lambda s: s.total, reverse=True)
    logger.info(f"[scoring] Scored {len(scores)} competitors")
    return scores


# ── Shared helper ─────────────────────────────────────────────────────────────

def _text(c: CompetitorModel) -> str:
    """Return lowercase joined text from all free-text fields for keyword matching."""
    return " ".join(filter(None, [c.notes, c.description])).lower()


# ── Dimension functions ───────────────────────────────────────────────────────

def _score_market_presence(c: CompetitorModel) -> int:
    score = 0
    if c.website:
        score += 4
    score += min(len(c.sources) * 2, 4)   # more indexed sources = more reach
    if c.description and len(c.description) > 100:
        score += 2
    return min(score, 10)


def _score_website(c: CompetitorModel) -> int:
    if not c.website:
        return 0
    score = 5
    if c.description:
        score += min(len(c.description) // 100, 3)
    if c.notes:
        score += 2
    return min(score, 10)


def _score_product_diversity(c: CompetitorModel) -> int:
    products = c.products_or_services or []
    if not products:
        return 0
    return min(int((len(products) / _PRODUCT_THRESHOLD) * 10), 10)


def _score_customer_trust(c: CompetitorModel) -> int:
    score = 0
    if len(c.sources) >= 2:
        score += 4
    if c.website:
        score += 2
    trust_kws = ["review", "rating", "trusted", "verified", "popular", "تقييم", "موثوق"]
    if any(kw in _text(c) for kw in trust_kws):
        score += 4
    return min(score, 10)


def _score_content_activity(c: CompetitorModel) -> int:
    social = len(c.social_links or [])
    score = min(social * (10 // _SOCIAL_THRESHOLD), 6)
    content_kws = ["blog", "content", "post", "article", "مدونة", "محتوى", "منشور"]
    if any(kw in _text(c) for kw in content_kws):
        score += 4
    return min(score, 10)


def _score_pricing_transparency(c: CompetitorModel) -> int:
    if c.pricing_info:
        return 10
    combined = _text(c) + " " + str(c.products_or_services or []).lower()
    pricing_kws = ["price", "pricing", "cost", "plan", "fee", "سعر", "تسعير", "اشتراك"]
    return 6 if any(kw in combined for kw in pricing_kws) else 0
