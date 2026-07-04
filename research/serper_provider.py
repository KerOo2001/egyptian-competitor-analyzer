"""
Serper.dev adapter — programmatic interface to the Serper search API.

The Research Agent still uses SerperDevTool (CrewAI's built-in) for its LLM
tool calls. This class is for direct programmatic access from Python code.
"""

import logging
from typing import Optional

import httpx

from config.settings import settings
from research.base import ResearchProvider

logger = logging.getLogger(__name__)


class SerperProvider(ResearchProvider):
    """Calls the Serper.dev REST API directly."""

    _SEARCH_URL = "https://google.serper.dev/search"

    @property
    def name(self) -> str:
        return "serper"

    def search(self, query: str, max_results: int = 5) -> list[dict]:
        """Return organic search results localised to Egypt."""
        logger.info(f"[serper] Querying: {query!r}")
        try:
            response = httpx.post(
                self._SEARCH_URL,
                headers={"X-API-KEY": settings.serper_api_key, "Content-Type": "application/json"},
                json={"q": query, "num": max_results, "gl": "eg", "hl": "ar"},
                timeout=15,
            )
            response.raise_for_status()
            results = [
                {
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", ""),
                }
                for item in response.json().get("organic", [])[:max_results]
            ]
            logger.info(f"[serper] Got {len(results)} results")
            return results
        except Exception as exc:
            logger.warning(f"[serper] Search failed: {exc}")
            return []

    def fetch_url(self, url: str, timeout: int = 10) -> Optional[str]:
        from research.web_scraper import WebContentFetcher
        return WebContentFetcher().fetch(url, timeout=timeout)
