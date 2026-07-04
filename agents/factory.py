"""
Agent factory functions.

Each function creates one focused agent with a single responsibility.
To add a new agent: add a create_<name>() function here and wire it in main.py.
"""

from crewai import Agent

from config.llm import create_llm, create_search_tool
from config.settings import settings
from research.tools import WebScraperTool


def create_researcher() -> Agent:
    """Collects raw competitor data from search + website content."""
    return Agent(
        role="Market Competitor Researcher for the Egyptian E-commerce Market",
        goal=(
            "Gather factual, well-sourced data about competitors related to {topic} "
            "in the Egyptian market. Use search to find competitors, then visit their "
            "websites to extract richer details: products, pricing, and unique selling points."
        ),
        backstory=(
            "You are a precise, methodical market research specialist. "
            "You use the search tool to discover competitors, then use the Website Content "
            "Scraper tool to read their About, Products, Pricing, and FAQ pages. "
            "You never invent information — if you cannot find it, leave the field empty. "
            "You do NOT analyze — analysis is someone else's job."
        ),
        tools=[create_search_tool(), WebScraperTool()],
        llm=create_llm(),
        verbose=settings.verbose,
    )


def create_verification_agent() -> Agent:
    """Cleans and deduplicates the raw competitor list."""
    return Agent(
        role="Data Quality Specialist",
        goal=(
            "Review the raw competitor list for {topic} and return a clean, "
            "deduplicated version. Remove duplicates, merge partial entries for the "
            "same company, and drop records with no website AND no description."
        ),
        backstory=(
            "You are a meticulous data quality analyst. You do not research new information "
            "and never invent data to fill gaps. You only clean what you receive: "
            "deduplicate, merge, and discard clearly empty records."
        ),
        llm=create_llm(),
        verbose=settings.verbose,
    )


def create_analyst() -> Agent:
    """Produces market insights from the verified competitor list."""
    return Agent(
        role="Competitive Analysis Expert for the Egyptian Market",
        goal=(
            "Analyze the verified competitor data for {topic} and produce clear, "
            "actionable insights: common patterns, market gaps, opportunities, threats, "
            "and top recommendations for a merchant in Egypt."
        ),
        backstory=(
            "You are a seasoned competitive strategy analyst. You turn structured "
            "competitor data into sharp business insights grounded in evidence. "
            "Your analysis is practical and focused on helping a small merchant find their edge. "
            "You always write your analysis in Arabic."
        ),
        llm=create_llm(),
        verbose=settings.verbose,
    )


def create_swot_analyst() -> Agent:
    """Produces one structured SWOT per competitor."""
    return Agent(
        role="SWOT Analysis Specialist",
        goal=(
            "Produce a detailed SWOT analysis for each competitor in the {topic} market. "
            "Base every point strictly on the provided research data — no guessing."
        ),
        backstory=(
            "You specialize in SWOT frameworks. You are disciplined, structured, and "
            "evidence-based. You produce exactly one SWOT per competitor. "
            "You never invent strengths or weaknesses. "
            "You always write SWOT content in Arabic."
        ),
        llm=create_llm(),
        verbose=settings.verbose,
    )


def create_strategist() -> Agent:
    """Writes Arabic strategic recommendations for the merchant."""
    return Agent(
        role="Business Strategist for Egyptian Merchants",
        goal=(
            "Write a clear, practical Arabic-language strategic recommendation section "
            "for a merchant selling {topic} in Egypt, based on the analysis and SWOT data."
        ),
        backstory=(
            "You are a business strategist who excels at communicating in Egyptian Arabic. "
            "You take analytical insights and SWOT results and turn them into concrete, "
            "numbered recommendations. You always close with one distinctive differentiator "
            "idea the merchant can use to stand out from every competitor."
        ),
        llm=create_llm(),
        verbose=settings.verbose,
    )
