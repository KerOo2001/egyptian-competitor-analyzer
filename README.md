# 🇪🇬 Egyptian Competitor Analyzer

A multi-agent AI system that researches competitors in the Egyptian market and generates structured, Arabic-language analysis reports — automatically.

---

## Features

- 🔍 **Multi-source research** — searches the web and scrapes competitor websites (About, Products, Pricing, FAQ)
- 📝 **Arabic report generation** — full analysis written in Egyptian Arabic
- 📦 **Structured Pydantic outputs** — every agent produces typed models, not free-form text
- 📊 **Deterministic competitor scoring** — 6-dimension scoring computed by Python, no LLM
- ⚡ **SWOT analysis** — one structured SWOT per competitor
- 📋 **Markdown report builder** — professional report assembled from structured data
- 🖥️ **Gradio web interface** — clean UI with live progress and one-click download
- 🔌 **Extensible provider architecture** — plug in Firecrawl, Tavily, or any source with minimal code

---

## Built With

| Tool | Role |
|---|---|
| [CrewAI](https://github.com/joaomdmoura/crewAI) | Multi-agent orchestration |
| [OpenRouter](https://openrouter.ai) | Configurable LLM provider |
| [Serper](https://serper.dev) | Default web search provider |
| [Gradio](https://gradio.app) | Web UI |
| [Pydantic](https://docs.pydantic.dev) | Data models and validation |
| [httpx](https://www.python-httpx.org) | HTTP client for web scraping |
| Python 3.13+ | Runtime |

---

## Architecture

```
User (Gradio UI / CLI)
        │
        ▼
  main.py — run_competitor_analysis(topic)
        │
        ▼
  ┌──────────────────────────────────────────────┐
  │           CrewAI Sequential Pipeline          │
  │                                              │
  │  1. Researcher  →  CompetitorList            │
  │  2. Verifier    →  CompetitorList (clean)    │
  │  3. Analyst     →  AnalysisReportModel       │
  │  4. SWOT Agent  →  SWOTReport                │
  │  5. Strategist  →  Arabic text               │
  └──────────────────────────────────────────────┘
        │
        ▼
  scoring/scorer.py — deterministic Python scores (no LLM)
        │
        ▼
  report/builder.py — Markdown report assembly (no LLM)
        │
        ▼
  Saved Report → output/<topic>_report.md
        │
        ▼
  Gradio Download Button
```

---

## Project Flow

1. **Research** — The Researcher uses Serper search and a website scraper to find 3–5 competitors and extract rich data (About, Products, Pricing, FAQ pages).
2. **Verification** — The Verifier deduplicates and cleans the raw list.
3. **Analysis** — The Analyst identifies patterns, gaps, opportunities, threats, and recommendations.
4. **SWOT** — The SWOT Agent produces one structured SWOT per competitor.
5. **Strategy** — The Strategist writes Arabic strategic recommendations.
6. **Scoring** — Python logic scores each competitor across 6 dimensions (no LLM).
7. **Report** — Python assembles the final Markdown report from all structured data.

---

## Folder Structure

```
egyptian-competitor-analyzer/
├── app.py                  # Gradio UI
├── main.py                 # Pipeline orchestrator + CLI entry point
│
├── config/
│   ├── settings.py         # All configurable values (Pydantic Settings)
│   └── llm.py              # LLM and search tool factories
│
├── agents/
│   └── factory.py          # One create_<agent>() function per agent
│
├── tasks/
│   └── definitions.py      # One create_<name>_task() function per task
│
├── models/
│   └── schemas.py          # All Pydantic models (CompetitorList, SWOTReport, etc.)
│
├── research/
│   ├── base.py             # ResearchProvider abstract interface
│   ├── serper_provider.py  # Serper API adapter
│   ├── web_scraper.py      # URL fetcher + HTML text extractor (stdlib only)
│   └── tools.py            # CrewAI tool wrappers (WebScraperTool)
│
├── scoring/
│   └── scorer.py           # Deterministic 6-dimension competitor scoring
│
├── report/
│   └── builder.py          # Markdown report renderer
│
├── storage/
│   └── repository.py       # ResearchRepository ABC + FileSystemRepository
│
└── output/                 # Generated reports (.md files)
```

---

## Getting Started

### Prerequisites

- Python 3.13+
- API keys for [OpenRouter](https://openrouter.ai), [Gemini](https://aistudio.google.com), and [Serper](https://serper.dev)

### Installation

```bash
git clone https://github.com/KerOo2001/egyptian-competitor-analyzer.git
cd egyptian-competitor-analyzer

python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### Configuration

```bash
cp .env.example .env
```

Open `.env` and fill in your API keys:

```env
OPENROUTER_API_KEY=your_openrouter_key
GEMINI_API_KEY=your_gemini_key
SERPER_API_KEY=your_serper_key
```

### Running

**Gradio web UI:**

```bash
python app.py
```

Then open `http://localhost:7860` in your browser.

**CLI:**

```bash
python main.py "food delivery apps"
```

Reports are saved to `output/<topic>_report.md`.

---

## Configuration Reference

All settings live in `config/settings.py` and can be overridden via `.env`:

| Variable | Default | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | required | OpenRouter API key |
| `OPENROUTER_MODEL` | `openrouter/google/gemini-2.0-flash-001` | Any model available on OpenRouter |
| `GEMINI_API_KEY` | required | Gemini embeddings key |
| `SERPER_API_KEY` | required | Serper.dev search key |
| `MAX_SEARCH_RESULTS` | `5` | Results per Serper query |
| `SCRAPE_TIMEOUT` | `10` | Seconds per URL fetch |
| `SCRAPE_MAX_CHARS` | `8000` | Max characters extracted per page |
| `EMBEDDER_MODEL` | `models/text-embedding-004` | Gemini embedding model |
| `OUTPUT_DIR` | `output` | Report output directory |
| `REPORT_LANGUAGE` | `ar` | Report language (`ar` = Arabic) |
| `VERBOSE` | `True` | CrewAI verbose logging |
| `LOG_LEVEL` | `INFO` | Python logging level |

---

## Screenshots

### Gradio Interface

*(Add screenshot here)*

### Sample Report

*(Add screenshot here)*

### SWOT Example

*(Add screenshot here)*

---

## Extending the Project

### How to Add a New Research Provider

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

### How to Add a New Agent

1. Add `create_<agent>()` to `agents/factory.py`
2. Add `create_<name>_task()` to `tasks/definitions.py`
3. Wire both into `build_crew()` in `main.py`

### How to Add a New Report Format

1. Create `report/<format>_builder.py`
2. Implement a function with the same signature as `build_markdown_report()`
3. Call it from `save_report()` in `main.py`

---

## Roadmap

- [ ] PDF export
- [ ] DOCX export
- [ ] Tavily research provider
- [ ] Firecrawl research provider
- [ ] Historical report comparison
- [ ] SQLite / PostgreSQL repository backend
- [ ] Improved scoring heuristics
- [ ] Improved scraping quality for Arabic-language sites
- [ ] Scheduled / automated reports

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

---

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history.

---

## License

This project does not currently have a license. The owner should choose and add one before others contribute or use the code commercially. See [LICENSE](LICENSE) for details.
