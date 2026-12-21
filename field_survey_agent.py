"""
Field Survey / Closed-Loop Invention Agent
===========================================
Uses Pydantic AI + native xAI support.

Features:
- Logs observations to an Excel file (survey_log.xlsx)
- Optional Firecrawl web research
- Structured outputs

Setup:
    pip install -r requirements.txt
    cp .env.example .env   # then edit with your keys
    python field_survey_agent.py
"""

import os
from datetime import datetime
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

load_dotenv()

EXCEL_FILE = "survey_log.xlsx"

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
class SurveyFinding(BaseModel):
    """Structured output for a field observation."""
    location: str = Field(description="Site or slope identifier")
    condition: str = Field(description="What was observed")
    severity: Literal["low", "medium", "high"]
    recommended_action: str
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence 0-1")
    sources: list[str] = Field(default_factory=list, description="URLs or references used")


# ---------------------------------------------------------------------------
# Excel helper
# ---------------------------------------------------------------------------
def _ensure_excel():
    """Create the Excel file with headers if it doesn't exist."""
    from openpyxl import Workbook, load_workbook

    if not os.path.exists(EXCEL_FILE):
        wb = Workbook()
        ws = wb.active
        ws.title = "Observations"
        ws.append(["Timestamp", "Location", "Condition", "Severity", "Notes"])
        wb.save(EXCEL_FILE)
        return

    # File exists — make sure headers are present
    wb = load_workbook(EXCEL_FILE)
    ws = wb.active
    if ws.max_row == 0 or ws["A1"].value != "Timestamp":
        ws.insert_rows(1)
        ws["A1"] = "Timestamp"
        ws["B1"] = "Location"
        ws["C1"] = "Condition"
        ws["D1"] = "Severity"
        ws["E1"] = "Notes"
        wb.save(EXCEL_FILE)


def log_to_excel(location: str, condition: str, severity: str, notes: str = "") -> str:
    """Append a row to the survey Excel log."""
    from openpyxl import load_workbook

    _ensure_excel()
    wb = load_workbook(EXCEL_FILE)
    ws = wb.active
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ws.append([timestamp, location, condition, severity, notes])
    wb.save(EXCEL_FILE)
    return f"Logged to {EXCEL_FILE}"


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------
def log_observation(
    location: str,
    condition: str,
    severity: Literal["low", "medium", "high"],
    notes: str = "",
) -> str:
    """Log a structured field observation into the Excel survey log."""
    try:
        result = log_to_excel(location, condition, severity, notes)
        print(f"[TOOL] {result}: {location} | {severity}")
        return result
    except Exception as e:
        return f"Failed to log observation: {e}"


def suggest_next_action(observation_summary: str) -> str:
    """Propose the next practical engineering or field action."""
    print(f"[TOOL] Suggesting next action for: {observation_summary}")
    return (
        "Recommend: re-inspect within 48 hours of dry weather, "
        "collect soil sample, and photograph the slope at 1 m intervals."
    )


async def research_web(ctx: RunContext[None], query: str) -> str:
    """Search the web using Firecrawl and return clean results."""
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key or api_key == "your_firecrawl_key_here":
        return "Firecrawl is not configured. Add FIRECRAWL_API_KEY to your .env file."

    try:
        from firecrawl import Firecrawl
        app = Firecrawl(api_key=api_key)
        result = app.search(query, limit=3)

        snippets = []
        # Newer SDK uses .web
        items = getattr(result, "web", None) or getattr(result, "data", None) or []
        for item in items[:3]:
            title = getattr(item, "title", "No title") or "No title"
            url = getattr(item, "url", "") or ""
            content = (
                getattr(item, "markdown", None)
                or getattr(item, "description", None)
                or ""
            )[:600]
            snippets.append(f"**{title}**\n{url}\n{content}")

        if snippets:
            return "\n\n---\n\n".join(snippets)
        return "No results found."
    except Exception as e:
        return f"Web research failed: {e}"


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------
agent = Agent(
    "xai:grok-4.7",
    output_type=SurveyFinding,
    system_prompt=(
        "You are a precise field-survey and engineering assistant for closed-loop "
        "invention and field work. Use tools to log observations to the Excel log, "
        "recommend next actions, and research external information when needed. "
        "Prefer structured outputs."
    ),
    tools=[log_observation, suggest_next_action, research_web],
)


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------
async def main():
    if not os.getenv("XAI_API_KEY"):
        print("Error: Set XAI_API_KEY in your .env file")
        return

    print("Field Survey Agent ready.\n")

    result = await agent.run(
        "I observed minor cracking on the east face of Slope-12 after heavy rain. "
        "Severity looks medium. Research any similar slope failure patterns in the area "
        "and recommend next actions. Log the observation."
    )

    print("\n=== Structured Result ===")
    print(result.output.model_dump_json(indent=2))
    print("\n=== Usage ===")
    print(result.usage)
    print(f"\nExcel log updated: {EXCEL_FILE}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
