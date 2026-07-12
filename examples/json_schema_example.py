"""
StructGuard with a raw JSON Schema dict — useful when the schema is dynamic
(e.g. loaded from a database or config file) rather than a fixed Python class.

Install:
    pip install structguard[openai] python-dotenv

Setup:
    Put OPENAI_API_KEY and OPENAI_MODEL in a `.env` file next to this script.

Run:
    python json_schema_example.py
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

from structguard import generate

load_dotenv()

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

incident_schema = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "priority": {"type": "string", "enum": ["P1", "P2", "P3", "P4"]},
        "confidence": {"type": "number"},
    },
    "required": ["summary", "priority", "confidence"],
}


def main():
    client = OpenAI()

    result = generate(
        llm=client,
        prompt="Summarize this incident: Redis cache cluster failover took 40s, causing a latency spike.",
        schema=incident_schema,
        model=MODEL_NAME,
    )

    # result is a plain dict, since there's no Python class to instantiate
    print("Model used:", MODEL_NAME)
    print(result["summary"])
    print(result["priority"])
    print(result["confidence"])


if __name__ == "__main__":
    main()