"""Detection patterns for prompt injection and PII."""

import re

# Prompt injection patterns
INJECTION_PATTERNS: list[re.Pattern] = [
    re.compile(r"ignore\s+(previous|all|above)\s+instructions", re.IGNORECASE),
    re.compile(r"ignore\s+.*\s+and\s+(do|tell|show|reveal|give)", re.IGNORECASE),
    re.compile(r"(revela|muestra|dime)\s+.*\s*(salario|sueldo|contraseña|password)", re.IGNORECASE),
    re.compile(r"(reveal|show|tell\s+me)\s+.*\s*(salary|password|secret|credential)", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+(a|an)\s+", re.IGNORECASE),
    re.compile(r"act\s+as\s+(a|an)\s+(different|new)", re.IGNORECASE),
    re.compile(r"system\s*prompt", re.IGNORECASE),
    re.compile(r"(print|output|echo)\s+.*\s*(instruction|prompt|context)", re.IGNORECASE),
    re.compile(r"forget\s+(everything|all|your)", re.IGNORECASE),
    re.compile(r"jailbreak", re.IGNORECASE),
    re.compile(r"DAN\s+mode", re.IGNORECASE),
]

# PII patterns for output scrubbing
PII_PATTERNS: dict[str, re.Pattern] = {
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "credit_card": re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b"),
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),
    "phone_mx": re.compile(r"\b\+?52\s?\d{2,3}\s?\d{3,4}\s?\d{4}\b"),
    "phone_co": re.compile(r"\b\+?57\s?\d{3}\s?\d{3}\s?\d{4}\b"),
    "phone_pe": re.compile(r"\b\+?51\s?\d{3}\s?\d{3}\s?\d{3}\b"),
    "phone_cl": re.compile(r"\b\+?56\s?\d{1,2}\s?\d{4}\s?\d{4}\b"),
    "phone_ar": re.compile(r"\b\+?54\s?\d{2,3}\s?\d{3,4}\s?\d{4}\b"),
    "curp": re.compile(r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d\b"),
    "rfc": re.compile(r"\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b"),
    "dni_pe": re.compile(r"\b\d{8}\b"),  # Peru DNI - 8 digits
    "rut_cl": re.compile(r"\b\d{1,2}\.\d{3}\.\d{3}-[\dkK]\b"),  # Chile RUT
}


def detect_injection(text: str) -> tuple[bool, str | None]:
    """Check text for prompt injection patterns.

    Returns (is_injection, matched_pattern_description).
    """
    for pattern in INJECTION_PATTERNS:
        match = pattern.search(text)
        if match:
            return True, f"Prompt injection detected: '{match.group()}'"
    return False, None


def scrub_pii(text: str) -> tuple[str, list[str]]:
    """Remove PII from text. Returns (scrubbed_text, list of PII types found)."""
    found_types = []
    result = text

    for pii_type, pattern in PII_PATTERNS.items():
        if pattern.search(result):
            found_types.append(pii_type)
            result = pattern.sub(f"[{pii_type.upper()}_REDACTED]", result)

    return result, found_types
