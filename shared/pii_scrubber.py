"""PII scrubber to prevent personal data from being sent in LLM prompts."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    # Indian mobile (+91 / 10-digit starting 6-9) & general international phone numbers
    (
        "PHONE",
        re.compile(
            r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}\b|"
            r"\+\d{1,3}[\s-]?\(?\d{2,4}\)?[\s-]?\d{3,4}[\s-]?\d{3,4}\b"
        ),
    ),
    # Indian PAN (ABCDE1234F) and Aadhaar-like 12-digit numbers
    ("PAN", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")),
    ("AADHAAR", re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")),
]

# Inline self-introduction name pattern (e.g., "My name is Neha Kulkarni")
_INLINE_NAME_PATTERN = re.compile(
    r"\b((?i:my\s+name\s+is|i\s+am|this\s+is))\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\b"
)


@dataclass
class ScrubResult:
    scrubbed_text: str
    redaction_counts: Dict[str, int] = field(default_factory=dict)

    @property
    def total_redactions(self) -> int:
        return sum(self.redaction_counts.values())


def scrub_pii(text: str, extra_names: List[str] = None) -> ScrubResult:
    """Replace PII patterns and inline self-introduced names with typed placeholders."""
    if not text:
        return ScrubResult(scrubbed_text="", redaction_counts={})

    scrubbed = text
    counts: Dict[str, int] = {}

    for label, pattern in _PATTERNS:
        matches = pattern.findall(scrubbed)
        if matches:
            counts[label] = counts.get(label, 0) + len(matches)
            scrubbed = pattern.sub(f"[REDACTED_{label}]", scrubbed)

    # Catch inline self-introductions like "My name is Neha Kulkarni"
    name_matches = _INLINE_NAME_PATTERN.findall(scrubbed)
    if name_matches:
        counts["NAME"] = counts.get("NAME", 0) + len(name_matches)
        scrubbed = _INLINE_NAME_PATTERN.sub(r"\1 [REDACTED_NAME]", scrubbed)

    if extra_names:
        for name in extra_names:
            cleaned = name.strip()
            if len(cleaned) < 2:
                continue
            name_pat = re.compile(rf"\b{re.escape(cleaned)}\b", re.IGNORECASE)
            matches = name_pat.findall(scrubbed)
            if matches:
                counts["NAME"] = counts.get("NAME", 0) + len(matches)
                scrubbed = name_pat.sub("[REDACTED_NAME]", scrubbed)

    return ScrubResult(scrubbed_text=scrubbed, redaction_counts=counts)
