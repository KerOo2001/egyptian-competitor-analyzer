# Contributing to Egyptian Competitor Analyzer

Thank you for considering a contribution! This project welcomes pull requests, bug reports, and feature suggestions.

---

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/<your-username>/egyptian-competitor-analyzer.git
   cd egyptian-competitor-analyzer
   ```
3. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   source .venv/bin/activate  # macOS / Linux
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and add your API keys.

---

## How to Contribute

### Reporting Bugs

Open an issue with:
- A clear title
- Steps to reproduce
- Expected vs. actual behaviour
- Python version and OS

### Suggesting Features

Open an issue describing:
- The problem you are solving
- Your proposed solution
- Any alternatives you considered

### Submitting a Pull Request

1. Create a branch: `git checkout -b feature/my-feature`
2. Make your changes
3. Verify imports still resolve: `python -c "from main import build_crew"`
4. Commit with a clear message
5. Push and open a pull request against `main`

---

## Areas Where Help Is Welcome

| Area | Description |
|---|---|
| Research providers | Add Tavily, Firecrawl, Google Maps adapters |
| Report formats | Add PDF or DOCX export |
| Storage backends | Add SQLite or PostgreSQL repository |
| Scoring heuristics | Improve the 6-dimension scoring logic |
| Arabic NLP | Better handling of Arabic text in scraper |
| Tests | Unit tests for `scoring/` and `report/` |

---

## Code Style

- Follow the existing module structure
- Add type hints to all functions
- Keep agent responsibilities separate (no analysis logic in the researcher, etc.)
- Do not hardcode API URLs or limits — use `config/settings.py`

---

## Questions?

Open a GitHub issue or discussion. All questions are welcome.
