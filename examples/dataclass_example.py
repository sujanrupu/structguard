"""
StructGuard with a stdlib dataclass schema (works with any provider — Groq shown here).

Install:
    pip install structguard[groq] python-dotenv

Setup:
    Put GROQ_API_KEY and GROQ_MODEL in a `.env` file next to this script.

Run:
    python dataclass_example.py
"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv
from groq import Groq

from structguard import generate

load_dotenv()

MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


@dataclass
class TicketSummary:
    title: str
    category: str
    urgent: bool


def main():
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    ticket_text = (
        "User reports they cannot check out — payment page hangs indefinitely "
        "after clicking 'Pay Now'. Happening for all users since this morning."
    )

    result = generate(
        llm=client,
        prompt=f"Classify this support ticket:\n\n{ticket_text}",
        schema=TicketSummary,
        model=MODEL_NAME,
    )

    print("Model used:", MODEL_NAME)
    print(f"Title:    {result.title}")
    print(f"Category: {result.category}")
    print(f"Urgent:   {result.urgent}")


if __name__ == "__main__":
    main()