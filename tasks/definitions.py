"""
Task factory functions.

Each function creates one focused task mapped to one agent.
To add a new task: add a create_<name>_task() function and wire it in main.py.
"""

from crewai import Agent, Task

from models.schemas import AnalysisReportModel, CompetitorList, SWOTReport


def create_research_task(researcher: Agent) -> Task:
    return Task(
        description=(
            "Research the main competitors for a merchant selling {topic} in Egypt.\n"
            "Steps:\n"
            "1. Use the search tool to find 3-5 real competitors.\n"
            "2. For each competitor, use the Website Content Scraper tool to visit their "
            "   website and extract: products, pricing, target audience, USPs.\n"
            "3. Record every source URL you used.\n"
            "Do NOT use more than 5 search queries. Do NOT invent any data."
        ),
        expected_output=(
            "A structured list of competitors, each with: name, website, description, "
            "products/services, target audience, pricing info, unique selling points, "
            "social links, and source URLs. Leave any unknown field empty."
        ),
        agent=researcher,
        output_pydantic=CompetitorList,
    )


def create_verification_task(verifier: Agent, research_task: Task) -> Task:
    return Task(
        description=(
            "Clean the competitor list for {topic} produced in the research task.\n"
            "1. Remove exact duplicates (same company, different entries).\n"
            "2. Merge partial duplicates into one complete entry.\n"
            "3. Remove entries that have neither a website nor a description.\n"
            "Do NOT add new information or invent data."
        ),
        expected_output=(
            "A cleaned, deduplicated competitor list with the same structure as the input. "
            "Only distinct, non-empty companies remain."
        ),
        agent=verifier,
        output_pydantic=CompetitorList,
        context=[research_task],
    )


def create_analysis_task(analyst: Agent, verification_task: Task) -> Task:
    return Task(
        description=(
            "Analyze the verified competitor data for the {topic} market in Egypt.\n"
            "Identify: common patterns, market gaps (unmet needs), opportunities, "
            "threats, and the top 3-5 actionable recommendations for a new merchant.\n"
            "IMPORTANT: Write ALL text values in Arabic."
        ),
        expected_output=(
            "A structured analysis with: market_overview (2-3 sentences), "
            "common_patterns, market_gaps, opportunities, threats, and recommendations. "
            "All text values must be written in Arabic."
        ),
        agent=analyst,
        output_pydantic=AnalysisReportModel,
        context=[verification_task],
    )


def create_swot_task(
    swot_agent: Agent,
    verification_task: Task,
    analysis_task: Task,
) -> Task:
    return Task(
        description=(
            "Produce a SWOT analysis for each competitor in the {topic} market.\n"
            "Use only the data provided in the research and analysis contexts.\n"
            "Generate exactly one SWOTAnalysis object per competitor.\n"
            "IMPORTANT: Write ALL text values in Arabic."
        ),
        expected_output=(
            "A SWOTReport containing one SWOTAnalysis per competitor. "
            "Each entry has: subject (competitor name), strengths, weaknesses, "
            "opportunities, threats — all evidence-based and written in Arabic."
        ),
        agent=swot_agent,
        output_pydantic=SWOTReport,
        context=[verification_task, analysis_task],
    )


def create_strategy_task(
    strategist: Agent,
    verification_task: Task,
    analysis_task: Task,
    swot_task: Task,
) -> Task:
    return Task(
        description=(
            "Write the strategic recommendations section in Egyptian Arabic for a merchant "
            "selling {topic}. Base every point on the analysis and SWOT data.\n"
            "Structure:\n"
            "- Numbered list of 3-5 strategic recommendations (Arabic)\n"
            "- One distinctive differentiator idea to stand out from all competitors\n"
            "Write in clear, practical Egyptian Arabic."
        ),
        expected_output=(
            "An Arabic-language section with numbered strategic recommendations "
            "and one distinctive differentiator idea at the end."
        ),
        agent=strategist,
        context=[verification_task, analysis_task, swot_task],
    )
