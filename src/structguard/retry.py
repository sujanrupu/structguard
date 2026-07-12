"""
Intelligent Retry Engine
==========================
On validation failure, builds targeted corrective feedback (exact fields and
error reasons) and re-prompts the model, instead of retrying blindly.
"""
from __future__ import annotations

from .validator import errors_to_feedback_prompt


def build_retry_prompt(original_prompt: str, errors: list[dict]) -> str:
    """Compose the next attempt's prompt: original instructions + corrective feedback."""
    feedback = errors_to_feedback_prompt(errors)
    return f"{original_prompt}\n\n---\n{feedback}"
