# Connected AI Agent Stack
## Field Survey / Closed-Loop Invention Orchestrator

This project connects the free tools from the original X post into a practical layered architecture.

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────┐
│                    Your Application                          │
│              (Field Survey / Invention Engine)               │
└──────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│              Core Agent Layer (Python)                       │
│   Pydantic AI  +  Official xAI SDK  +  Structured Outputs   │
│                                                              │
│   Tools:                                                     │
│   • log_observation / suggest_next_action                    │
│   • Firecrawl (web research)                                 │
│   • Custom domain tools                                      │
└──────────────────────────────────────────────────────────────┘
                            │
          ┌────────────────┬────────────────┬─────────────────┐
          │                 │                 │
┌─────────▼──────┐  ┌───────▼──────┐  ┌──────▼──────────┐
│   LiteLLM      │  │  Trigger.dev │  │ Cloudflare      │
│  (routing +    │  │  (durable    │  │ Agents          │
│   budgets)     │  │   jobs)      │  │ (stateful edge) │
└───────────────┘  └─────────────┘  └────────────────┘

Supporting tools:
• Activepieces  → No-code SaaS connectors (Slack, Sheets, etc.)
• Daytona       → Secure code execution sandboxes
• Mastra        → TypeScript alternative if your stack is TS-first
• Claude Cookbooks → Pattern reference (tool use, routing, loops)
```

## Recommended Starting Path

1. **Core**: Pydantic AI + xAI SDK (this repo)
2. **Web access**: Add Firecrawl as a tool
3. **Durability**: Wrap long jobs in Trigger.dev or Cloudflare Agents later
4. **Connectors**: Use Activepieces when you need visual SaaS wiring

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy environment file and add your keys
cp .env.example .env
# Edit .env and set XAI_API_KEY (required)
# Optionally set FIRECRAWL_API_KEY

# 3. Run the example agent
python field_survey_agent.py
```

## Files

- `field_survey_agent.py` — Main Pydantic AI agent with tools
- `xai_sdk_field_survey_orchestrator.py` — Lower-level raw SDK example
- `requirements.txt` — Dependencies
- `.env.example` — Environment template

## Next Steps

- Replace the placeholder tools with your real survey / invention systems
- Add Firecrawl for external research
- Add durability with Trigger.dev when jobs become long-running
- Connect Activepieces for Slack / Sheets notifications
