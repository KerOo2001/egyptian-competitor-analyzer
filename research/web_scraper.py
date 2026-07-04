"""
Lightweight website content fetcher.
Uses only Python stdlib (html.parser) and httpx — no third-party HTML parser needed.
"""

import logging
from html.parser import HTMLParser
from typing import Optional
from urllib.parse import urljoin, urlparse

import httpx

from config.settings import settings

logger = logging.getLogger(__name__)

_TARGET_PATHS = [
    "/about", "/about-us", "/products", "/services",
    "/pricing", "/plans", "/blog", "/faq",
]

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "ar,en;q=0.9",
}


class _TextExtractor(HTMLParser):
    """Stdlib-only HTML to plain text. Skips script/style/nav/footer noise."""

    _SKIP_TAGS = {"script", "style", "head", "nav", "footer", "meta", "link", "noscript"}

    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self._SKIP_TAGS:
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            text = data.strip()
            if text:
                self._parts.append(text)

    def get_text(self) -> str:
        return " ".join(self._parts)


class WebContentFetcher:
    """Fetches and extracts readable text from web pages."""

    def fetch(self, url: str, timeout: int | None = None) -> Optional[str]:
        """Return cleaned text from *url*, or None on any failure."""
        timeout = timeout or settings.scrape_timeout
        try:
            response = httpx.get(
                url,
                headers=_HEADERS,
                timeout=timeout,
                follow_redirects=True,
            )
            response.raise_for_status()
            extractor = _TextExtractor()
            extractor.feed(response.text)
            text = extractor.get_text()
            if not text:
                return None
            truncated = text[:settings.scrape_max_chars]
            logger.info(f"[scraper] {len(truncated)} chars from {url}")
            return truncated
        except httpx.TimeoutException:
            logger.warning(f"[scraper] Timeout fetching {url}")
            return None
        except httpx.HTTPStatusError as exc:
            logger.warning(f"[scraper] HTTP {exc.response.status_code} for {url}")
            return None
        except Exception as exc:
            logger.warning(f"[scraper] Failed to fetch {url}: {exc}")
            return None

    def discover_pages(self, base_url: str) -> dict[str, str]:
        """
        Probe common sub-pages (About, Products, Pricing, Blog, FAQ).
        Returns {page_label: text_content} for every page that responds.
        """
        parsed = urlparse(base_url)
        root = f"{parsed.scheme}://{parsed.netloc}"
        found: dict[str, str] = {}

        for path in _TARGET_PATHS:
            content = self.fetch(urljoin(root, path))
            if content:
                label = path.strip("/").replace("-", " ").title()
                found[label] = content
                logger.info(f"[scraper] Discovered page: {root}{path}")

        return found
