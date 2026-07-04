# 🇪🇬 Egyptian Competitor Analyzer

A multi-agent AI system that produces structured, Arabic-language competitor analysis reports for the Egyptian market.

Built with **CrewAI**, **OpenRouter (Gemini 2.0 Flash)**, **Serper**, and **Gradio**.

---

## Architecture Overview

```
User (Gradio UI / CLI)
        │
        ▼
  main.py  ──  run_competitor_analysis(topic)
        │
        ▼
  ┌─────────────────────────────────────────────┐
  │            CrewAI Sequential Pipeline        │
  │                                             │
  │  1. Researcher    → CompetitorList          │
  │  2. Verifier      → CompetitorList (clean)  │
  │  3. Analyst       → AnalysisReportModel     │
  │  4. SWOT Agent    → SWOTReport              │
  │  5. Strategist    → Arabic text             │
  └─────────────────────────────────────────────┘
        │
        ▼
  scoring/scorer.py   — deterministic Python scores (no LLM)
        │
        ▼
  report/builder.py   — Markdown report assembly (no LLM)
        │
        ▼
  Final Markdown Report  →  saved to output/
```

---

## Project Flow

1. **Research** — The Researcher uses Serper search + a website scraper to find 3-5 competitors and extract rich data (About, Products, Pricing, FAQ pages).
2. **Verification** — The Verifier deduplicates and cleans the raw list.
3. **Analysis** — The Analyst identifies patterns, gaps, opportunities, threats, and recommendations.
4. **SWOT** — The SWOT Agent produces one structured SWOT per competitor.
5. **Strategy** — The Strategist writes Arabic strategic recommendations.
6. **Scoring** — Python logic scores each competitor on 6 dimensions (no LLM).
7. **Report** — Python assembles the final Markdown report from all structured data.

---

## Folder Structure

```
crewai_competitor/
├── app.py              # Gradio UI
├── main.py             # Pipeline orchestrator + CLI entry point
│
├── config/
│   ├── settings.py     # All configurable values (Pydantic Settings)
│   └── llm.py          # LLM and search tool factories
│
├── agents/
│   └── factory.py      # One create_<agent>() function per agent
│
├── tasks/
│   └── definitions.py  # One create_<name>_task() function per task
│
├── models/
│   └── schemas.py      # All Pydantic models (CompetitorList, SWOTReport, etc.)
│
├── research/
│   ├── base.py         # ResearchProvider abstract interface
│   ├── serper_provider.py  # Serper API adapter
│   ├── web_scraper.py  # URL fetcher + HTML text extractor
│   └── tools.py        # CrewAI tool wrappers (WebScraperTool)
│
├── scoring/
│   └── scorer.py       # Deterministic 6-dimension competitor scoring
│
├── report/
│   └── builder.py      # Markdown report renderer
│
├── storage/
│   └── repository.py   # ResearchRepository ABC + FileSystemRepository
│
└── output/             # Generated reports (Markdown + JSON)
```

---

## Configuration

All settings live in `config/settings.py` and can be overridden via `.env`:

| Variable | Default | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | required | OpenRouter API key |
| `OPENROUTER_MODEL` | `openrouter/google/gemini-2.0-flash-001` | LLM model |
| `GEMINI_API_KEY` | required | Gemini embeddings key |
| `SERPER_API_KEY` | required | Serper.dev search key |
| `MAX_SEARCH_RESULTS` | `5` | Results per Serper query |
| `SCRAPE_TIMEOUT` | `10` | Seconds per URL fetch |
| `OUTPUT_DIR` | `output` | Report output directory |
| `REPORT_LANGUAGE` | `ar` | Report language (`ar` / `en`) |
| `VERBOSE` | `True` | CrewAI verbose logging |
| `LOG_LEVEL` | `INFO` | Python logging level |

---

## How to Add a New Research Provider

1. Create `research/<name>_provider.py`
2. Subclass `ResearchProvider` from `research/base.py`
3. Implement `name`, `search()`, and `fetch_url()`
4. Wrap it as a CrewAI tool in `research/tools.py`
5. Add the tool to the relevant agent in `agents/factory.py`

```python
# research/tavily_provider.py
from research.base import ResearchProvider

class TavilyProvider(ResearchProvider):
    @property
    def name(self) -> str:
        return "tavily"

    def search(self, query: str, max_results: int = 5) -> list[dict]:
        ...

    def fetch_url(self, url: str, timeout: int = 10) -> str | None:
        ...
```

---

## How to Add a New Agent

1. Add `create_<agent>()` to `agents/factory.py`
2. Add `create_<name>_task()` to `tasks/definitions.py`
3. Wire both into `build_crew()` in `main.py`
4. Add the task to the `tasks` dict so its output is accessible

---

## How to Add a New Report Format

1. Create `report/<format>_builder.py`
2. Implement a `build_<format>_report(topic, competitors, analysis, swot_report, scores, strategy_text, generated_at)` function with the same signature as `build_markdown_report()`
3. Call your builder from `save_report()` in `main.py`

---

## Running

```bash
# Gradio UI
python app.py

# CLI
python main.py "food delivery apps"
```

---

## Dependencies

```
crewai
crewai-tools
gradio
httpx
pydantic
pydantic-settings
python-dotenv
```
