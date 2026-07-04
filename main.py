"""
Main entry point and pipeline orchestrator.

build_crew()              — assembles the CrewAI pipeline
run_competitor_analysis() — runs the full pipeline and returns a Markdown report
save_report()             — persists the report to disk
"""

import asyncio
import logging
import os
import time
from datetime import datetime
from pathlib import Path
from datetime import timezone, timedelta
from typing import Any, TypeVar

_CAIRO_TZ = timezone(timedelta(hours=3))

from crewai import Crew, Process, Task

from agents.factory import (
    create_analyst,
    create_researcher,
    create_strategist,
    create_swot_analyst,
    create_verification_agent,
)
from config.settings import settings
from models.schemas import AnalysisReportModel, CompetitorList, SWOTReport
from report.builder import build_markdown_report
from scoring.scorer import score_all
from tasks.definitions import (
    create_analysis_task,
    create_research_task,
    create_strategy_task,
    create_swot_task,
    create_verification_task,
)

# ── Logging setup ───────────────────────────��───────────────────────────────��─
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Set once at import time — CrewAI requires GEMINI_API_KEY as an env var
os.environ["GEMINI_API_KEY"] = settings.gemini_api_key

T = TypeVar("T")


# ── Crew builder ───────────────���──────────────────────────────────────────────

def build_crew() -> tuple[Crew, dict[str, Task]]:
    """
    Assemble the 5-agent sequential pipeline.

    Returns (crew, tasks_dict) so run_competitor_analysis() can access each
    task's structured pydantic output after kickoff.
    """
    researcher        = create_researcher()
    verifier          = create_verification_agent()
    analyst           = create_analyst()
    swot_agent        = create_swot_analyst()
    strategist        = create_strategist()

    research_task     = create_research_task(researcher)
    verification_task = create_verification_task(verifier, research_task)
    analysis_task     = create_analysis_task(analyst, verification_task)
    swot_task         = create_swot_task(swot_agent, verification_task, analysis_task)
    strategy_task     = create_strategy_task(strategist, verification_task, analysis_task, swot_task)

    crew = Crew(
        agents=[researcher, verifier, analyst, swot_agent, strategist],
        tasks=[research_task, verification_task, analysis_task, swot_task, strategy_task],
        process=Process.sequential,
        memory=False,
        embedder={
            "provider": "google-generativeai",
            "config": {
                "model": settings.embedder_model,
                "api_key": settings.gemini_api_key,
            },
        },
        verbose=settings.verbose,
    )

    return crew, {
        "research":     research_task,
        "verification": verification_task,
        "analysis":     analysis_task,
        "swot":         swot_task,
        "strategy":     strategy_task,
    }


# ── Pipeline runner ──────────────────────────────────────────────────���────────

async def run_competitor_analysis(topic: str) -> str:
    """
    Run the full competitor analysis pipeline.
    Returns a Markdown-formatted report string.
    """
    logger.info(f"=== Starting analysis | topic: {topic!r} ===")
    start = time.perf_counter()

    crew, tasks = build_crew()
    logger.info("Crew assembled. Launching pipeline...")

    result = await crew.kickoff_async(inputs={"topic": topic})

    elapsed = time.perf_counter() - start
    logger.info(f"Pipeline finished in {elapsed:.1f}s")

    # ── Extract structured outputs (graceful fallback if JSON is malformed) ───
    competitors: CompetitorList = _extract(
        tasks["verification"], CompetitorList,
        fallback=_extract(tasks["research"], CompetitorList, CompetitorList(competitors=[])),
    )
    logger.info(f"Competitors collected: {len(competitors.competitors)}")

    analysis: AnalysisReportModel = _extract(
        tasks["analysis"], AnalysisReportModel,
        fallback=AnalysisReportModel(
            market_overview=str(result),
            common_patterns=[], market_gaps=[],
            opportunities=[], threats=[], recommendations=[],
        ),
    )

    swot_report: SWOTReport = _extract(
        tasks["swot"], SWOTReport,
        fallback=SWOTReport(analyses=[]),
    )

    strategy_text = str(result)

    # ── Deterministic scoring (Python, no LLM) ────────────────────��───────────
    logger.info("Computing competitor scores...")
    scores = score_all(competitors)

    # ── Assemble Markdown report (Python, no LLM) ─────────────────────────────
    logger.info("Building Markdown report...")
    report = build_markdown_report(
        topic=topic,
        competitors=competitors,
        analysis=analysis,
        swot_report=swot_report,
        scores=scores,
        strategy_text=strategy_text,
        generated_at=datetime.now(_CAIRO_TZ),
    )

    logger.info(f"Report ready — {len(report):,} chars")
    return report


def _extract(task: Any, model_class: type[T], fallback: T | None = None) -> T | None:
    """Safely pull the pydantic output from a task; return fallback on failure."""
    try:
        if task.output is not None and task.output.pydantic is not None:
            return task.output.pydantic
    except Exception as exc:
        logger.warning(f"Could not extract {model_class.__name__} from task output: {exc}")
    return fallback


# ── Report persistence ────────────────────────────────────────────────────────

def save_report(topic: str, report: str) -> Path:
    """Write the Markdown report to disk and return its path."""
    output_dir = Path(settings.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_topic = "".join(c if c.isalnum() or c in "-_" else "_" for c in topic)
    output_path = output_dir / f"{safe_topic}_report.md"
    try:
        output_path.write_text(report, encoding="utf-8")
        logger.info(f"Report saved → {output_path}")
    except OSError as exc:
        logger.error(f"Failed to save report: {exc}")
        raise
    return output_path


# ── CLI entry point ───────────────────────────────────────────────────────────

async def main(topic: str = "labubu") -> None:
    result = await run_competitor_analysis(topic)
    path = save_report(topic, result)
    print(result)
    print(f"\nReport saved to: {path}")


if __name__ == "__main__":
    import sys
    topic_arg = sys.argv[1] if len(sys.argv) > 1 else "labubu"
    asyncio.run(main(topic_arg))
