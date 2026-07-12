"""
StructGuard + Anthropic
=========================
Install:
    pip install structguard[anthropic] python-dotenv

Setup:
    Put ANTHROPIC_API_KEY and ANTHROPIC_MODEL in a `.env` file next to this
    script (see the provided dummy .env for the expected format).

Run:
    python anthropic_example.py
"""
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from anthropic import Anthropic

from structguard import generate, RetryLimitExceeded

load_dotenv()

MODEL_NAME = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")


class Incident(BaseModel):
    summary: str
    priority: str
    confidence: float


def main():
    client = Anthropic()  # reads ANTHROPIC_API_KEY from env (loaded via load_dotenv above)

    prompt = (
        "Summarize this incident: Database connection pool exhausted, "
        "causing intermittent 500 errors on the checkout service since 14:02 UTC."
    )

    try:
        result = generate(
            llm=client,
            prompt=prompt,
            schema=Incident,
            model=MODEL_NAME,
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


if __name__ == "__main__":
    main()