"""
xAI / SpaceXAI SDK Integration Example
======================================
Focused on AI orchestrator + field-survey / closed-loop style workflows.

Requirements:
    pip install xai-sdk python-dotenv pydantic

Set your API key:
    export XAI_API_KEY="your_key_here"
"""

import json
import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from xai_sdk import Client
from xai_sdk.chat import system, user, tool, tool_result

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
load_dotenv()
API_KEY = os.getenv("XAI_API_KEY")
if not API_KEY:
    raise RuntimeError("Set XAI_API_KEY environment variable")

client = Client(api_key=API_KEY)

# ---------------------------------------------------------------------------
# Tool definitions (replace the bodies with real systems)
# ---------------------------------------------------------------------------
def log_observation(
    location: str,
    condition: str,
    severity: Literal["low", "medium", "high"],
    notes: str = "",
) -> str:
    """Log a structured field observation."""
    # TODO: write to your database / survey system
    record = {
        "location": location,
        "condition": condition,
        "severity": severity,
        "notes": notes,
    }
    print(f"[TOOL] Logged observation: {record}")
    return f"Observation logged successfully for {location}."


def suggest_next_action(observation_summary: str) -> str:
    """Propose the next engineering or field action."""
    # TODO: call your closed-loop decision engine
    print(f"[TOOL] Suggesting next action for: {observation_summary}")
    return (
        "Recommend: re-inspect within 48 hours of dry weather, "
        "collect soil sample, and photograph the slope at 1 m intervals."
    )


TOOLS = [
    tool(
        name="log_observation",
        description="Log a structured field observation into the survey system.",
        parameters={
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "Site or slope identifier"},
                "condition": {"type": "string", "description": "What was observed"},
                "severity": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "Risk level",
                },
                "notes": {"type": "string", "description": "Additional free-text notes"},
            },
            "required": ["location", "condition", "severity"],
        },
    ),
    tool(
        name="suggest_next_action",
        description="Propose the next practical action given an observation summary.",
        parameters={
            "type": "object",
            "properties": {
                "observation_summary": {
                    "type": "string",
                    "description": "Concise summary of the finding",
                },
            },
            "required": ["observation_summary"],
        },
    ),
]

TOOL_MAP = {
    "log_observation": log_observation,
    "suggest_next_action": suggest_next_action,
}


# ---------------------------------------------------------------------------
# Structured output model (optional final extraction)
# ---------------------------------------------------------------------------
class SurveyFinding(BaseModel):
    location: str
    condition: str
    severity: Literal["low", "medium", "high"]
    recommended_action: str
    confidence: float = Field(ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Core orchestrator loop
# ---------------------------------------------------------------------------
def run_field_survey_turn(user_message: str, model: str = "grok-4.7") -> str:
    """
    Run one turn of a field-survey / invention orchestrator.
    Handles tool calls until the model returns a final answer.
    """
    chat = client.chat.create(
        model=model,
        tools=TOOLS,
        messages=[
            system(
                "You are a precise field-survey and engineering assistant. "
                "Use the available tools to log observations and recommend next actions. "
                "Be concise, cite what you observe, and prefer structured tool use."
            )
        ],
    )

    chat.append(user(user_message))

    # Tool-calling loop
    max_rounds = 8
    for _ in range(max_rounds):
        response = chat.sample()

        if not getattr(response, "tool_calls", None):
            # Final answer
            return response.content or "(empty response)"

        # Execute all tool calls from this response
        for tc in response.tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                args = {}

            func = TOOL_MAP.get(name)
            if func is None:
                result = f"Unknown tool: {name}"
            else:
                try:
                    result = func(**args)
                except TypeError as e:
                    result = f"Tool argument error: {e}"

            chat.append(tool_result(str(result), tool_call_id=tc.id))

    return "Max tool rounds reached without a final answer."


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=== xAI SDK Field Survey Orchestrator Demo ===\n")

    sample_prompt = (
        "North slope site NS-14: soft soil after heavy rain, "
        "two fence posts leaning approximately 15 degrees, "
        "minor surface cracking visible. Log the observation and recommend next steps."
    )

    print(f"User: {sample_prompt}\n")
    final = run_field_survey_turn(sample_prompt)
    print("\n=== Final response ===")
    print(final)
    print("\nDone.")
