"""
StructGuard + Groq
=====================
Install:
    pip install structguard[groq] python-dotenv

Setup:
    Put GROQ_API_KEY and GROQ_MODEL in a `.env` file next to this script
    (see the provided dummy .env for the expected format).

Run:
    python groq_example.py

NOTE on models: Groq hosts several open-weight models (Llama, Mixtral, etc.)
behind an OpenAI-compatible chat API, so the client shape is identical to
OpenAI's — `.chat.completions.create()`. The main thing to get right is the
GROQ_MODEL value in your .env, since it must match one of Groq's currently
hosted model IDs (these change over time — check
https://console.groq.com/docs/models for the current list). Not every
hosted model supports JSON mode; StructGuard requests
`response_format={"type": "json_object"}` automatically, so pick a model
that's documented as JSON-mode compatible (most current Llama 3.x models
on Groq are).
"""
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from groq import Groq

from structguard import generate, RetryLimitExceeded

load_dotenv()

MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


class Incident(BaseModel):
    summary: str
    priority: str
    confidence: float


def main():
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))  # explicit, but Groq() also auto-reads GROQ_API_KEY

    prompt = (
        "Summarize this incident: Database connection pool exhausted, "
        "causing intermittent 500 errors on the checkout service since 14:02 UTC."
    )

    try:
        result = generate(
            llm=client,
            prompt=prompt,
            schema=Incident,
            model=MODEL_NAME,   # <-- pulled from GROQ_MODEL in .env
            max_retries=2,
            return_report=True,
        )
    except RetryLimitExceeded as e:
        print(f"Gave up after {e.attempts} attempts: {e.last_error}")
        return

    incident = result.data
    print("Model used:", MODEL_NAME)
    print("Summary:   ", incident.summary)
    print("Priority:  ", incident.priority)
    print("Confidence:", incident.confidence)
    print()
    print("Report:", result.report)
    print()
    print(f"Tokens in/out: {result.report.tokens_input}/{result.report.tokens_output}"
          "  (Groq's inference speed makes this a good fit for high-retry-tolerance pipelines)")


if __name__ == "__main__":
    main()