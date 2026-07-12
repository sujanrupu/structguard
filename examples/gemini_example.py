"""
StructGuard + Google Gemini
==============================
Install:
    pip install structguard[gemini] python-dotenv

Setup:
    Put GOOGLE_API_KEY and GEMINI_MODEL in a `.env` file next to this script
    (see the provided dummy .env for the expected format).

Run:
    python gemini_example.py

IMPORTANT — Gemini client shape is different from OpenAI/Anthropic:
    Those SDKs give you one client object you call `.chat.completions.create()`
    or `.messages.create()` on. Gemini instead wants you to construct a
    `GenerativeModel` instance *per model name* first, then call
    `.generate_content()` on THAT object.

    So for StructGuard, the `llm=` argument must be the `GenerativeModel`
    instance (not the top-level `google.generativeai` module, and not the
    result of `genai.configure(...)`, which returns None). That's why we
    build the model using MODEL_NAME from .env below, then pass the model
    object itself into generate().
"""
import os
from dotenv import load_dotenv
from pydantic import BaseModel
import google.generativeai as genai

from structguard import generate, RetryLimitExceeded

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")


class Incident(BaseModel):
    summary: str
    priority: str
    confidence: float


def main():
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

    # Build the model instance yourself, using the model name from .env —
    # this IS the object you pass as llm=.
    model = genai.GenerativeModel(MODEL_NAME)

    prompt = (
        "Summarize this incident: Database connection pool exhausted, "
        "causing intermittent 500 errors on the checkout service since 14:02 UTC."
    )

    try:
        result = generate(
            llm=model,                 # <-- the GenerativeModel instance, not the genai module
            prompt=prompt,
            schema=Incident,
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