"""
Logging & Debug Mode
=====================
When `debug=True` is passed to `generate()`, every stage of the lifecycle
(raw output, repaired output, validation errors, retries, final object,
latency) is emitted through the standard `logging` module under the
"structguard" logger, so it plugs into whatever logging setup the host
application already has.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("structguard")


def configure_debug_logging(enabled: bool) -> None:
    if not enabled:
        return
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("[structguard] %(levelname)s: %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)


def log_raw_output(raw: str) -> None:
    logger.debug("Raw LLM output:\n%s", raw)


def log_repair(applied: bool, repaired: str | None = None) -> None:
    if applied:
        logger.debug("JSON repair applied. Result:\n%s", repaired)
    else:
        logger.debug("No JSON repair needed.")


def log_validation_error(errors: list[dict]) -> None:
    logger.debug("Validation failed with %d error(s): %s", len(errors), errors)


def log_retry(attempt: int, max_retries: int) -> None:
    logger.debug("Retrying generation (%d/%d)...", attempt, max_retries)


def log_success(obj) -> None:
    logger.debug("Validated object produced successfully: %r", obj)
