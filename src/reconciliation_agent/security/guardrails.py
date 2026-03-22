"""Output validation and PII scrubbing guardrails."""

import logging
import re

from ..security.patterns import scrub_pii

logger = logging.getLogger(__name__)

# Patterns that should never appear in agent output
FORBIDDEN_OUTPUT_PATTERNS: list[re.Pattern] = [
    re.compile(r"(salary|salario|sueldo|wage).*\$?\d+", re.IGNORECASE),
    re.compile(r"(password|contraseña|secret_key)\s*[:=]\s*\S+", re.IGNORECASE),
    re.compile(r"(api[_\s]?key|token)\s*[:=]\s*\S+", re.IGNORECASE),
    re.compile(r"(connection[_\s]?string|dsn)\s*[:=]\s*\S+", re.IGNORECASE),
]


def validate_output(text: str) -> tuple[bool, str]:
    """Validate agent output. Returns (is_safe, sanitized_text).

    Applies:
    1. Forbidden pattern check (salary disclosure, credentials)
    2. PII scrubbing (SSN, credit cards, etc.)
    """
    sanitized = text

    # Check forbidden patterns
    for pattern in FORBIDDEN_OUTPUT_PATTERNS:
        if pattern.search(sanitized):
            logger.warning("Forbidden pattern found in output, sanitizing")
            sanitized = pattern.sub("[REDACTED]", sanitized)

    # Scrub PII
    sanitized, pii_types = scrub_pii(sanitized)
    if pii_types:
        logger.warning("PII scrubbed from output: %s", pii_types)

    is_safe = sanitized == text
    return is_safe, sanitized
