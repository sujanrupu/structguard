"""
StructGuard — error handling, retries, and debug logging.

Install:
    pip install structguard[anthropic] python-dotenv

Setup:
    Put ANTHROPIC_API_KEY and ANTHROPIC_MODEL in a `.env` file next to this
    script.

Run:
    python error_handling_example.py
"""
import logging
import os

from dotenv import load_dotenv
from pydantic import BaseModel
from anthropic import Anthropic

from structguard import (
    generate,
    RetryLimitExceeded,
    SchemaValidationError,
    JsonRepairError,
    UnsupportedProviderError,
)

load_dotenv()

MODEL_NAME = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")


class Incident(BaseModel):
    summary: str
    priority: str
    confidence: float


def main():
    # Turn on debug logging to see: raw LLM output, whether repair was applied,
    # validation errors per attempt, and retry counts.
    logging.basicConfig(level=logging.DEBUG)

    client = Anthropic()

    try:
        result = generate(
            llm=client,
            prompt="Summarize this incident: API gateway returning 502s intermittently.",
            schema=Incident,
            model=MODEL_NAME,
            max_retries=2,     # 3 total attempts
            debug=True,
            return_report=True,
        )
        print("Model used:", MODEL_NAME)
        print("Success:", result.data)
        print("Retries needed:", result.report.retries)

    except RetryLimitExceeded as e:
        # All attempts exhausted — inspect e.attempts and e.last_error
        print(f"Gave up after {e.attempts} attempts.")
        print("Last underlying error:", e.last_error)

    except SchemaValidationError as e:
        # Only reachable if you call validate()/generate() in a way that
        # surfaces a single validation failure directly (e.g. max_retries=0)
        for err in e.errors:
            print(f"  {err['field']}: {err['issue']}")

    except JsonRepairError as e:
        print("Could not parse the model's output as JSON at all:", e.raw_output[:200])

    except UnsupportedProviderError:
        print("The `llm=` client isn't a recognized OpenAI/Anthropic/Gemini/Groq/Ollama client.")


if __name__ == "__main__":
    main()