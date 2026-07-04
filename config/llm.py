import os

from crewai import LLM
from crewai_tools import SerperDevTool

from config.settings import settings


def create_llm() -> LLM:
    return LLM(
        model=settings.openrouter_model,
        base_url="https://openrouter.ai/api/v1",
        api_key=settings.openrouter_api_key,
    )


def create_search_tool() -> SerperDevTool:
    os.environ["SERPER_API_KEY"] = settings.serper_api_key
    return SerperDevTool()
