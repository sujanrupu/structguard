"""
StructGuard + OpenAI
=====================
Install:
    pip install structguard[openai] python-dotenv

Setup:
    Put OPENAI_API_KEY and OPENAI_MODEL in a `.env` file next to this script
    (see the provided dummy .env for the expected format).

Run:
    python openai_example.py
"""
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from openai import OpenAI

from structguard import generate, RetryLimitExceeded

load_dotenv()  # reads .env into environment variables

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


class Incident(BaseModel):
    summary: str
    priority: str          # "P1" | "P2" | "P3" | "P4"
    confidence: float       # 0.0 - 1.0


def main():
    client = OpenAI()  # reads OPENAI_API_KEY from env (loaded via load_dotenv above)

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