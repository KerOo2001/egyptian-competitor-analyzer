# Changelog

All notable changes to this project will be documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.0.0] - 2026-07-05

### Added

- Multi-agent CrewAI pipeline: Researcher → Verifier → Analyst → SWOT → Strategist
- `WebScraperTool` — agents can now read competitor websites (About, Products, Pricing, FAQ)
- `ResearchProvider` abstract base class for pluggable data sources
- `SerperProvider` — programmatic Serper.dev adapter
- Deterministic 6-dimension competitor scoring (`scoring/scorer.py`)
- Structured Pydantic models for every pipeline stage (`CompetitorList`, `AnalysisReportModel`, `SWOTReport`, `CompetitorScore`)
- Markdown report builder (`report/builder.py`) — assembled from structured data, no extra LLM call
- `ResearchRepository` ABC + `FileSystemRepository` default implementation
- Gradio 6.x web UI with live progress stages and download button
- Cairo timezone support for report timestamps
- Full Arabic output across all agents (Analyst, SWOT, Strategist)
- `config/settings.py` — all configurable values in one place
- `.env.example`, `.gitignore`, `requirements.txt`, `pyproject.toml`
- `CONTRIBUTING.md`, `CHANGELOG.md`

### Architecture

- Sequential pipeline with graceful fallbacks on malformed LLM output
- Python logging throughout (`logging.basicConfig`)
- `os.environ["GEMINI_API_KEY"]` set once at module import, not inside `build_crew()`
- Pinned dependency versions for reproducible installs

---

## [Unreleased]

### Planned

- PDF and DOCX export
- Tavily and Firecrawl research providers
- SQLite / PostgreSQL repository backend
- Historical report comparison
- Unit test suite
