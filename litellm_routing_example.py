"""
Optional: LiteLLM routing layer
===============================
Use this if you want to route between Grok and other models
with budget controls, fallbacks, or observability.

Install: pip install litellm

Then either:
1. Use LiteLLM as a proxy server, or
2. Call it directly from Python as shown below.
"""

import os
from dotenv import load_dotenv
import litellm

load_dotenv()

def call_with_routing(prompt: str, model: str = "xai/grok-4.7"):
    """
    Example of calling Grok (or other models) through LiteLLM.
    LiteLLM uses the 'xai/' prefix for Grok models.
    """
    response = litellm.completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        api_key=os.getenv("XAI_API_KEY"),
        # Optional: add fallbacks, timeouts, budget limits, etc.
        # fallbacks=["openai/gpt-4o-mini"],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    result = call_with_routing("Summarize the risks of slope cracking after heavy rain.")
    print(result)
