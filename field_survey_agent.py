"""
Field Survey / Closed-Loop Invention Agent
===========================================
Uses Pydantic AI + official xAI SDK.

Optional tools:
- Firecrawl for web research
- Your own domain tools (log observation, etc.)

Setup:
    pip install -r requirements.txt
    cp .env.example .env   # then edit with your keys
    python field_survey_agent.py
"""

import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel

load_dotenv()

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
# Tools
# ---------------------------------------------------------------------------
def log_observation(
    location: str,
    condition: str,
    severity: Literal["low", "medium", "high"],
    notes: str = "",
) -> str:
    """Log a structured field observation into the survey system."""
    record = {
        "location": location,
        "condition": condition,
        "severity": severity,
        "notes": notes,
    }
    print(f"[TOOL] Logged observation: {record}")
    # TODO: replace with real database / API call
    return f"Observation logged successfully for {location}."


def suggest_next_action(observation_summary: str) -> str:
    """Propose the next practical engineering or field action."""
    print(f"[TOOL] Suggesting next action for: {observation_summary}")
    # TODO: replace with your closed-loop decision engine
    return (
        "Recommend: re-inspect within 48 hours of dry weather, "
        "collect soil sample, and photograph the slope at 1 m intervals."
    )


async def research_web(ctx: RunContext[None], query: str) -> str:
    """Search the web and return clean markdown content using Firecrawl."""
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        return "Firecrawl is not configured (set FIRECRAWL_API_KEY)."

    try:
        from firecrawl import Firecrawl
        app = Firecrawl(api_key=api_key)
        result = app.search(query, limit=3)
        # Return a concise summary of the top results
        if hasattr(result, "data") and result.data:
            snippets = []
            for item in result.data[:3]:
                title = getattr(item, "title", "No title")
                url = getattr(item, "url", "")
                markdown = getattr(item, "markdown", "")[:500]
                snippets.append(f"**{title}** ({url})\n{markdown}")
            return "\n\n".join(snippets)
        return "No results found."
    except Exception as e:
        return f"Web research failed: {e}"


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------
# Pydantic AI supports xAI via the OpenAI-compatible interface
model = OpenAIModel(
    "grok-4.7",
    base_url="https://api.x.ai/v1",
    api_key=os.getenv("XAI_API_KEY"),
)

agent = Agent(
    model=model,
    result_type=SurveyFinding,
    system_prompt=(
        "You are a precise field-survey and engineering assistant for closed-loop "
        "invention and field work. Use tools to log observations, recommend actions, "
        "and research external information when needed. Prefer structured outputs."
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

    print("Field Survey Agent ready. Example run:\n")

    result = await agent.run(
        "I observed minor cracking on the east face of Slope-12 after heavy rain. "
        "Severity looks medium. Research any similar slope failure patterns in the area "
        "and recommend next actions. Log the observation."
    )

    print("\n=== Structured Result ===")
    print(result.data.model_dump_json(indent=2))
    print("\n=== Usage ===")
    print(result.usage())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
