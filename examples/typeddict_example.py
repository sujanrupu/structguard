"""
StructGuard with a TypedDict schema (works with any provider — Gemini shown here).

Install:
    pip install structguard[gemini] python-dotenv

Setup:
    Put GOOGLE_API_KEY and GEMINI_MODEL in a `.env` file next to this script.

Run:
    python typeddict_example.py
"""
import os
from typing import TypedDict
from dotenv import load_dotenv
import google.generativeai as genai

from structguard import generate

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")


class UserProfile(TypedDict):
    name: str
    age: int
    role: str


def main():
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    model = genai.GenerativeModel(MODEL_NAME)

    text = "John Doe, 29, works as a backend engineer on the platform team."

    result = generate(
        llm=model,
        prompt=f"Extract structured user info from this text:\n\n{text}",
        schema=UserProfile,
    )

    # result is a plain dict here for TypedDict too, matching the TypedDict shape
    print("Model used:", MODEL_NAME)
    print(result["name"], result["age"], result["role"])


if __name__ == "__main__":
    main()