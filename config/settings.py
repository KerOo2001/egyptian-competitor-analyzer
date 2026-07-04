from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── LLM / API credentials ─────────────────────────────────────────────────
    openrouter_api_key: str
    openrouter_model: str = "openrouter/google/gemini-2.0-flash-001"
    gemini_api_key: str
    serper_api_key: str

    # ── Research ──────────────────────────────────────────────────────────────
    max_search_results: int = 5        # results per Serper query
    scrape_timeout: int = 10           # seconds per URL fetch
    scrape_max_chars: int = 8_000      # max chars extracted per page

    # ── LLM embedder ─────────────────────────────────────────────────────────
    embedder_model: str = "models/text-embedding-004"

    # ── Output ────────────────────────────────────────────────────────────────
    output_dir: str = "output"
    report_language: str = "ar"        # "ar" = Arabic, "en" = English (future)

    # ── Runtime ───────────────────────────────────────────────────────────────
    verbose: bool = True
    log_level: str = "INFO"


settings = Settings()
