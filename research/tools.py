"""
CrewAI-compatible tool wrappers around the research layer.

Add new tools here when integrating additional data sources
(Firecrawl, Tavily, LinkedIn, etc.) — agents in factory.py pick them up.
"""

import logging
from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from research.web_scraper import WebContentFetcher

logger = logging.getLogger(__name__)


class _ScrapeInput(BaseModel):
    url: str = Field(description="The full URL to fetch and extract text from")


class WebScraperTool(BaseTool):
    """
    Gives the Research Agent the ability to read the content of any URL.
    Used to enrich competitor profiles with About, Products, Pricing, and FAQ content.
    """

    name: str = "Website Content Scraper"
    description: str = (
        "Fetches and returns the readable text content from a given website URL. "
        "Use this after finding a competitor with the search tool to read their "
        "About page, product listings, pricing page, blog, or FAQ section."
    )
    args_schema: Type[BaseModel] = _ScrapeInput

    def _run(self, url: str) -> str:
        logger.info(f"[WebScraperTool] Scraping: {url}")
        from config.settings import settings
        content = WebContentFetcher().fetch(url, timeout=settings.scrape_timeout)
        if not content:
            return f"Could not retrieve content from: {url}"
        return content
