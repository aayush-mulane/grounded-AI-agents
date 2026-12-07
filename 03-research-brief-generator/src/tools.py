"""Deterministic source loader, fact extractor, and sentence-level citation fact-checker."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

from .schemas import ClaimAuditRow, SourceDocument, VerifiedFact

# Matches percentages, currency figures, multipliers, or multi-digit stats
FIGURE_PATTERN = re.compile(
    r"(?:INR|Rs\.?|USD|\$|₹)?\s*\d[\d,]*(?:\.\d+)?\s*(?:%|crore|cr|lakh|million|billion|trillion|x|GW|GWh|M|B)?\b",
    re.I,
)
MD_LINK_PATTERN = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")


def load_source_pack(file_path: str) -> Tuple[str, List[SourceDocument]]:
    """
    Tool 1: Load a .json or .csv source pack and validate that every source has an https:// URL.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Source file not found: {path}")

    ext = path.suffix.lower()
    topic = path.stem.replace("_", " ").title()
    raw_items: List[Dict[str, str]] = []

    if ext == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            topic = str(payload.get("topic", topic))
            raw_items = list(payload.get("sources", []))
        elif isinstance(payload, list):
            raw_items = payload
        else:
            raise ValueError("JSON source pack must be an object with 'sources' or a list of sources.")
    elif ext == ".csv":
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        if "topic" in df.columns and len(df) > 0 and df["topic"].iloc[0].strip():
            topic = df["topic"].iloc[0].strip()
        raw_items = df.to_dict(orient="records")
    else:
        raise ValueError(f"Unsupported source pack format '{ext}'. Use .json or .csv.")

    if not raw_items:
        raise ValueError("Source pack contains 0 sources.")

    sources: List[SourceDocument] = []
    for idx, item in enumerate(raw_items, start=1):
        url = str(item.get("url", "")).strip()
        if not url.startswith("https://"):
            raise ValueError(
                f"Source #{idx} ('{item.get('title', 'Untitled')}') has invalid or non-HTTPS URL: '{url}'"
            )
        excerpt = str(item.get("excerpt", "")).strip()
        if not excerpt:
            raise ValueError(f"Source #{idx} has an empty excerpt.")
        sources.append(
            SourceDocument(
                source_id=str(item.get("source_id", f"S{idx}")).strip() or f"S{idx}",
                title=str(item.get("title", f"Source {idx}")).strip() or f"Source {idx}",
                url=url,
                published_date=str(item.get("published_date", "2026")).strip() or "2026",
                excerpt=excerpt,
            )
        )

    return topic, sources


def _split_sentences(text: str) -> List[str]:
    """Split text into sentences without breaking URLs, decimals, or markdown links."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    sentences: List[str] = []
    for ln in lines:
        if ln.startswith("#"):
            continue
        # Strip leading markdown bullet/numbering for analysis
        clean_ln = re.sub(r"^(?:[-*]\s+|\d+\.\s+)", "", ln).strip()
        # Split on sentence-ending punctuation followed by whitespace + capital letter
        parts = re.split(r"(?<=[.!?])\s+(?=[A-Z\[])", clean_ln)
        for p in parts:
            if p.strip():
                sentences.append(p.strip())
    return sentences


def _extract_numeric_tokens(text_without_links: str) -> List[str]:
    """Extract numeric tokens (excluding bare 4-digit years like 2025/2026 when standalone)."""
    matches = []
    for m in FIGURE_PATTERN.finditer(text_without_links):
        token = m.group(0).strip()
        # Ignore bare digits that are empty or trivial single-digit list markers
        digits_only = re.sub(r"[^\d.]", "", token)
        if not digits_only:
            continue
        matches.append(token)
    return matches


def extract_fact_table(sources: List[SourceDocument]) -> List[VerifiedFact]:
    """
    Tool 2: Deterministically extract verified numeric facts & verbatim quotes from loaded sources.
    Separates fact extraction from brief drafting so the writer never invents figures.
    """
    facts: List[VerifiedFact] = []
    counter = 1
    for src in sources:
        for sent in _split_sentences(src.excerpt):
            figs = _extract_numeric_tokens(sent)
            if figs:
                facts.append(
                    VerifiedFact(
                        fact_id=f"F{counter}",
                        figure=", ".join(figs[:3]),
                        verbatim_quote=sent,
                        source_id=src.source_id,
                        source_title=src.title,
                        url=src.url,
                        published_date=src.published_date,
                    )
                )
                counter += 1
    return facts


def _number_exists_in_text(num_token: str, source_text: str) -> bool:
    """Check if the numeric value in num_token appears verbatim (ignoring commas/spacing) in source_text."""
    raw_digits = re.sub(r"[^\d.]", "", num_token)
    if not raw_digits:
        return True
    normalized_src = source_text.replace(",", "")
    return raw_digits in normalized_src


def verify_brief_citations(
    brief_markdown: str,
    sources: List[SourceDocument],
) -> Tuple[str, List[ClaimAuditRow], int]:
    """
    Tool 3: Deterministic sentence-level fact-checker.
    Every sentence containing a figure MUST:
      1. Have an inline [Title](https://...) citation
      2. Cite a URL present verbatim in `sources`
      3. Contain numbers that exist verbatim in the cited source excerpt
    Unverified sentences are stripped from the returned brief and logged in ClaimAuditRow.
    """
    url_to_source: Dict[str, SourceDocument] = {s.url: s for s in sources}
    audit_rows: List[ClaimAuditRow] = []
    stripped_count = 0
    kept_lines: List[str] = []

    for raw_line in brief_markdown.splitlines():
        stripped_line = raw_line.strip()
        if (
            not stripped_line
            or stripped_line.startswith("#")
            or stripped_line.startswith(">")
            or stripped_line.startswith("**Prepared:**")
        ):
            kept_lines.append(raw_line)
            continue

        # Check each sentence on this line
        links_in_line = MD_LINK_PATTERN.findall(stripped_line)
        cited_urls = [u for _, u in links_in_line]
        # Remove URLs & link titles before scanning for numeric figures
        text_no_urls = MD_LINK_PATTERN.sub(r"\1", stripped_line)
        clean_for_nums = re.sub(r"^(?:[-*]\s+|\d+\.\s+)", "", text_no_urls)
        figures = _extract_numeric_tokens(clean_for_nums)

        if not figures:
            kept_lines.append(raw_line)
            continue

        if not cited_urls:
            stripped_count += 1
            audit_rows.append(
                ClaimAuditRow(
                    sentence=stripped_line,
                    figures_found=figures,
                    cited_urls=[],
                    url_verified=False,
                    figure_in_source=False,
                    status="STRIPPED_UNCITED",
                )
            )
            continue

        unknown_urls = [u for u in cited_urls if u not in url_to_source]
        if unknown_urls:
            stripped_count += 1
            audit_rows.append(
                ClaimAuditRow(
                    sentence=stripped_line,
                    figures_found=figures,
                    cited_urls=cited_urls,
                    url_verified=False,
                    figure_in_source=False,
                    status="STRIPPED_BAD_URL",
                )
            )
            continue

        combined_cited_text = " ".join(
            f"{url_to_source[u].title} {url_to_source[u].published_date} {url_to_source[u].excerpt}"
            for u in cited_urls
        )
        missing_figs = [f for f in figures if not _number_exists_in_text(f, combined_cited_text)]
        if missing_figs:
            stripped_count += 1
            audit_rows.append(
                ClaimAuditRow(
                    sentence=stripped_line,
                    figures_found=figures,
                    cited_urls=cited_urls,
                    url_verified=True,
                    figure_in_source=False,
                    status="STRIPPED_UNVERIFIED_FIGURE",
                )
            )
            continue

        kept_lines.append(raw_line)
        audit_rows.append(
            ClaimAuditRow(
                sentence=stripped_line,
                figures_found=figures,
                cited_urls=cited_urls,
                url_verified=True,
                figure_in_source=True,
                status="VERIFIED",
            )
        )

    return "\n".join(kept_lines), audit_rows, stripped_count
