"""
StructGuard + Ollama (local models, no API key)
==================================================
Install:
    pip install structguard python-dotenv
    pip install ollama          # Ollama's official Python client
    # also make sure the Ollama daemon is running locally: `ollama serve`
    # and you've pulled the model named in .env: `ollama pull llama3.1`

Setup:
    Put OLLAMA_MODEL in a `.env` file next to this script (no key needed —
    Ollama runs locally). See the provided dummy .env for the expected format.

Run:
    python ollama_example.py
"""
import os
from dotenv import load_dotenv
from pydantic import BaseModel
import ollama

from structguard import generate, RetryLimitExceeded

load_dotenv()

MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.1")


class Incident(BaseModel):
    summary: str
    priority: str
    confidence: float


def main():
    # ollama.Client() talks to the local daemon at http://localhost:11434 by default
    client = ollama.Client()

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