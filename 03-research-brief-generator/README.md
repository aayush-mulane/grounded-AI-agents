# Agent 3: Research Brief Generator — Decoupled FactTable & Claim Auditing

**Proves:** **Decoupled fact-extraction and synthesis**, source-isolated drafting, automated **sentence-level claim & citation auditing**, hallucination stripping, adversarial break-testing, and HITL sign-off gating.

## Problem
End-to-end LLM summarization routinely introduces silent figure rounding (`27.6%` → `~28%`), uncited secondary statistics, or subtly mangled citation URLs. Decision-grade market briefs require every single quantitative claim to trace verbatim to a vetted HTTPS source.

## 4-Stage Verification Pipeline
1. **Source Hygiene (`load_source_pack`):** Validates `.json` and `.csv` source packs and rejects non-HTTPS or empty-excerpt sources at ingestion.
2. **Deterministic Verbatim Extraction (`extract_fact_table`):** Separates fact extraction from prose synthesis by pulling every numeric statistic and verbatim quote into a structured `FactTable` before any LLM drafting occurs.
3. **Source-Isolated Synthesis:** Drafts a concise 1-page brief strictly from the `FactTable` (never raw unconstrained web dumps), powered by Gemini with 3-tier automatic API failover (`Primary Key -> Fallback Key -> Silent Deterministic Engine`).
4. **Automated Sentence-Level Claim Auditor (`verify_brief_citations`):** Inspects every sentence containing a figure and verifies: (a) inline `[Title](https://...)` citation present, (b) exact verbatim URL match against loaded sources, and (c) verbatim numeric match in the cited source text. Failing claims are **automatically stripped** and logged in the **Claim Audit Table** prior to HITL approval.

## Evaluation (`eval/results.csv`)
- **25 / 25 tests passing**, including **4 adversarial break tests** proving the auditor intercepts and strips:
  1. Uncited numeric statistics (`STRIPPED_UNCITED`)
  2. Hallucinated or mangled URL slugs (`STRIPPED_BAD_URL`)
  3. Hallucinated figures paired with valid URLs (`STRIPPED_UNVERIFIED_FIGURE`)
  4. Non-HTTPS source URLs (rejected at ingestion)

## Testing Guide
See [`HOW_TO_TEST.md`](./HOW_TO_TEST.md) for evaluation walkthroughs across all 3 Indian market source packs (EV 2W, Quick Commerce, UPI).
