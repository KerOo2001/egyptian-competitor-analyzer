"""
Abstract repository interface + default file-system implementation.

To swap to a database backend later:
  1. Subclass ResearchRepository
  2. Implement save(), load(), list_topics(), compare()
  3. Instantiate your class wherever FileSystemRepository is currently used
"""

import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)


class ResearchRepository(ABC):
    """
    Persistence contract for analysis results.
    Implementations can use SQLite, PostgreSQL, Redis, or any other store.
    """

    @abstractmethod
    def save(self, topic: str, report: str, metadata: Optional[dict[str, Any]] = None) -> str:
        """Persist a report. Returns a unique report_id string."""
        ...

    @abstractmethod
    def load(self, report_id: str) -> Optional[dict[str, Any]]:
        """Load a report by id. Returns None if not found."""
        ...

    @abstractmethod
    def list_topics(self) -> list[str]:
        """Return all distinct topics that have been analysed."""
        ...

    @abstractmethod
    def compare(self, topic: str) -> list[dict[str, Any]]:
        """Return all past reports for *topic* (for trend analysis)."""
        ...


class FileSystemRepository(ResearchRepository):
    """
    Default implementation: stores reports as JSON files on disk.
    Zero additional dependencies — swap for a DB-backed class when needed.
    """

    def __init__(self, output_dir: str = "output") -> None:
        self._dir = Path(output_dir)
        self._dir.mkdir(parents=True, exist_ok=True)

    def save(self, topic: str, report: str, metadata: Optional[dict] = None) -> str:
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in topic)
        now = datetime.utcnow()
        report_id = f"{safe}_{now.strftime('%Y%m%d_%H%M%S')}"

        payload = {
            "id": report_id,
            "topic": topic,
            "report": report,
            "generated_at": now.isoformat(),
            "metadata": metadata or {},
        }

        path = self._dir / f"{report_id}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info(f"[storage] Saved → {path}")
        return report_id

    def load(self, report_id: str) -> Optional[dict]:
        path = self._dir / f"{report_id}.json"
        if not path.exists():
            logger.warning(f"[storage] Not found: {report_id}")
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            logger.error(f"[storage] Failed to read {report_id}: {exc}")
            return None

    def list_topics(self) -> list[str]:
        """Return distinct topics, preserving insertion order."""
        seen: set[str] = set()
        topics: list[str] = []
        for p in sorted(self._dir.glob("*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                topic = data.get("topic", "")
                if topic and topic not in seen:
                    seen.add(topic)
                    topics.append(topic)
            except Exception as exc:
                logger.warning(f"[storage] Skipping unreadable file {p.name}: {exc}")
        return topics

    def compare(self, topic: str) -> list[dict]:
        """Return all past reports for *topic*, oldest first."""
        results = []
        for p in sorted(self._dir.glob("*.json")):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if data.get("topic") == topic:
                    results.append(data)
            except Exception as exc:
                logger.warning(f"[storage] Skipping unreadable file {p.name}: {exc}")
        return results
