"""
Gradio UI for the Egyptian Competitor Analyzer.
All CrewAI logic lives in main.py — this file is purely the interface layer.
"""

import asyncio

import gradio as gr

from main import run_competitor_analysis, save_report

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TITLE = "🇪🇬 Egyptian Competitor Analyzer"
SUBTITLE = "Analyze competitors in the Egyptian market using CrewAI."

# Stage messages shown sequentially while the crew is running (one per agent)
_STAGES = [
    "🔍 Researching competitors...",
    "🔎 Verifying and cleaning data...",
    "📊 Analyzing the market...",
    "⚡ Running SWOT analysis...",
    "✍️ Writing strategic recommendations...",
    "📋 Compiling final report...",
]

# Seconds to display each stage before advancing to the next
_STAGE_INTERVAL = 12


# ---------------------------------------------------------------------------
# Helper: build a consistent yield-tuple for the four output components
# ---------------------------------------------------------------------------

def _build_update(
    message: str,
    *,
    report: str | None,
    file_path: str | None,
    btn_interactive: bool,
) -> tuple:
    """Return a 4-tuple of gr.update() objects matching the output components."""
    return (
        gr.update(value=message, visible=True),                         # status_md
        gr.update(value=report or "", visible=report is not None),      # output_md
        gr.update(value=file_path, visible=file_path is not None),      # download_btn
        gr.update(interactive=btn_interactive),                          # analyze_btn
    )


# ---------------------------------------------------------------------------
# Main analysis handler (async generator → Gradio streaming)
# ---------------------------------------------------------------------------

async def _run_analysis(topic: str):
    """
    Async generator consumed by Gradio's streaming click handler.

    Yields progressive status messages while the CrewAI pipeline runs, then
    yields the final report and download path when complete.
    """
    if not topic or not topic.strip():
        raise gr.Error("Please enter a product or topic to analyze.")

    topic = topic.strip()

    # Show the first stage immediately and lock the button
    yield _build_update(
        _STAGES[0],
        report=None,
        file_path=None,
        btn_interactive=False,
    )

    # Launch the crew as a background asyncio task so we can yield progress
    task = asyncio.create_task(run_competitor_analysis(topic))

    stage_idx = 1
    while not task.done():
        try:
            # Wait up to _STAGE_INTERVAL seconds; shield keeps task alive on timeout
            await asyncio.wait_for(asyncio.shield(task), timeout=_STAGE_INTERVAL)
        except asyncio.TimeoutError:
            # Task is still running — advance the visible stage label
            if stage_idx < len(_STAGES):
                yield _build_update(
                    _STAGES[stage_idx],
                    report=None,
                    file_path=None,
                    btn_interactive=False,
                )
                stage_idx += 1

    # Retrieve result; any exception raised inside the crew is re-raised here
    try:
        report = task.result()
    except Exception as exc:
        raise gr.Error(f"Analysis failed: {exc}") from exc

    # Persist the report to disk via the existing save_report() utility
    file_path = save_report(topic, report)

    yield _build_update(
        "✅ Analysis completed.",
        report=report,
        file_path=str(file_path),
        btn_interactive=True,
    )


# ---------------------------------------------------------------------------
# UI layout
# ---------------------------------------------------------------------------

def build_ui() -> gr.Blocks:
    theme = gr.themes.Soft(
        primary_hue="blue",
        secondary_hue="slate",
        neutral_hue="gray",
        font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui"],
    )

    with gr.Blocks(theme=theme, title=TITLE) as demo:

        # ── Header ──────────────────────────────────────────────────────────
        gr.Markdown(f"# {TITLE}")
        gr.Markdown(f"*{SUBTITLE}*")
        gr.Markdown("---")

        # ── Input row ───────────────────────────────────────────────────────
        with gr.Row(equal_height=True):
            with gr.Column(scale=5):
                topic_input = gr.Textbox(
                    label="Product / Topic",
                    placeholder="e.g. food delivery apps, fintech startups, beauty brands in Egypt",
                    lines=1,
                    max_lines=1,
                )
            with gr.Column(scale=1, min_width=160):
                analyze_btn = gr.Button(
                    "Analyze",
                    variant="primary",
                    size="lg",
                )

        # ── Status indicator (hidden until analysis starts) ──────────────────
        status_md = gr.Markdown(visible=False)

        gr.Markdown("---")

        # ── Report output (hidden until analysis completes) ──────────────────
        gr.Markdown("### Analysis Report")
        output_md = gr.Markdown(visible=False)

        # ── Download button (hidden until report is ready) ───────────────────
        download_file = gr.DownloadButton(
            label="⬇️ Download Report",
            visible=False,
            variant="secondary",
        )

        # ── Event binding ────────────────────────────────────────────────────
        analyze_btn.click(
            fn=_run_analysis,
            inputs=[topic_input],
            outputs=[status_md, output_md, download_file, analyze_btn],
        )

    return demo


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    ui = build_ui()
    ui.launch(share=False)
