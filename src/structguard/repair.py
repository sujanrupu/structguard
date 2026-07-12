"""
Automatic JSON Repair Engine
=============================
LLMs frequently emit JSON that's *almost* valid: trailing commas, markdown
code fences, single quotes, unescaped newlines, unclosed braces, etc.
This module tries a sequence of cheap, deterministic fixes before giving up.

Design note: we deliberately avoid a heavy grammar-based JSON parser here to
keep the SDK dependency-free. Each `_fix_*` step is idempotent and safe to
chain.
"""
from __future__ import annotations

import json
import re
from typing import Any

from .exceptions import JsonRepairError


def _strip_code_fences(text: str) -> str:
    text = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    return fence.group(1) if fence else text


def _extract_json_span(text: str) -> str:
    """Grab the outermost {...} or [...] span, ignoring leading/trailing prose."""
    start_candidates = [i for i in (text.find("{"), text.find("[")) if i != -1]
    if not start_candidates:
        return text
    start = min(start_candidates)
    end_brace = text.rfind("}")
    end_bracket = text.rfind("]")
    end = max(end_brace, end_bracket)
    if end == -1 or end < start:
        return text[start:]
    return text[start : end + 1]


def _fix_trailing_commas(text: str) -> str:
    return re.sub(r",\s*([\]}])", r"\1", text)


def _fix_single_quotes(text: str) -> str:
    # Only applied as a last-resort fallback (risky if strings contain apostrophes),
    # so it's kept separate and only used in the final repair attempt.
    return re.sub(r"'([^']*)'", r'"\1"', text)


def _fix_unescaped_newlines_in_strings(text: str) -> str:
    # Collapse raw newlines/tabs that appear inside string literals.
    out, in_string, escape = [], False, False
    for ch in text:
        if escape:
            out.append(ch)
            escape = False
            continue
        if ch == "\\":
            out.append(ch)
            escape = True
            continue
        if ch == '"':
            in_string = not in_string
            out.append(ch)
            continue
        if in_string and ch in ("\n", "\t"):
            out.append("\\n" if ch == "\n" else "\\t")
            continue
        out.append(ch)
    return "".join(out)


def _fix_unclosed_braces(text: str) -> str:
    opens = text.count("{") - text.count("}")
    sq_opens = text.count("[") - text.count("]")
    if opens > 0:
        text += "}" * opens
    if sq_opens > 0:
        text += "]" * sq_opens
    return text


REPAIR_STEPS = [
    _strip_code_fences,
    _extract_json_span,
    _fix_unescaped_newlines_in_strings,
    _fix_trailing_commas,
    _fix_unclosed_braces,
]


def repair_json(raw_output: str) -> tuple[dict | list, bool]:
    """
    Attempt to parse `raw_output` as JSON, applying repair steps as needed.

    Returns (parsed_object, repair_was_applied).
    Raises JsonRepairError if no combination of fixes yields valid JSON.
    """
    if not raw_output or not raw_output.strip():
        raise JsonRepairError("Empty response from LLM; nothing to parse.", raw_output=raw_output)

    # Fast path: already valid JSON.
    try:
        return json.loads(raw_output), False
    except json.JSONDecodeError:
        pass

    text = raw_output
    for step in REPAIR_STEPS:
        text = step(text)
        try:
            return json.loads(text), True
        except json.JSONDecodeError:
            continue

    # Last resort: single-quote conversion (riskier, tried last).
    text = _fix_single_quotes(text)
    try:
        return json.loads(text), True
    except json.JSONDecodeError as exc:
        raise JsonRepairError(
            f"Could not repair malformed JSON: {exc}",
            raw_output=raw_output,
        ) from exc
