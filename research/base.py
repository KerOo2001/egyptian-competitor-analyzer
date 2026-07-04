"""
Abstract adapter interface for research data sources.

To add a new provider (Firecrawl, Tavily, Google Maps, etc.):
  1. Create research/<provider_name>_provider.py
  2. Subclass ResearchProvider and implement search() and fetch_url()
  3. Register it in config/settings.py under enabled_sources
"""

from abc import ABC, abstractmethod
from typing import Optional


class ResearchProvider(ABC):
    """Pluggable interface for any data source used by the research layer."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique provider identifier (e.g. 'serper', 'firecrawl')."""
        ...

    @abstractmethod
    def search(self, query: str, max_results: int = 5) -> list[dict]:
        """
        Run a search query and return results.

        Each result dict has keys: 'title', 'url', 'snippet'.
        Return an empty list (never raise) on any failure.
        """
        ...

    @abstractmethod
    def fetch_url(self, url: str, timeout: int = 10) -> Optional[str]:
        """
        Fetch and return plain text content from *url*.
        Return None on any failure — callers must tolerate None.
        """
        ...
