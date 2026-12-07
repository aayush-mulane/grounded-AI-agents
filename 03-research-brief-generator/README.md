# Agent 3: Research Brief Generator (Source-Disciplined 1-Page Market Brief)

**Proves:** Source discipline, separated fact extraction vs. drafting, automated sentence-level fact-checking, and human-in-the-loop approval.

## Problem
Standard LLMs frequently invent plausible-sounding market statistics, round numbers inaccurately, or mangle citation URLs. A credible market brief requires **every single figure** to be traceable verbatim to a verified source URL.

## Approach & 4-Stage Pipeline
1. **`load_source_pack`**: Validates `.json` / `.csv` source packs and rejects non-HTTPS or empty-excerpt sources.
2. **`extract_fact_table`**: Deterministically extracts every numeric figure and verbatim sentence quote into a structured `FactTable` before any drafting occurs.
3. **Source-Isolated Drafting**: In Live Mode, Gemini (`gemini-3.5-flash-lite`) receives *only* the `FactTable` (never raw unconstrained web dumps); in Demo Mode, a citation-locked brief is assembled deterministically.
4. **`verify_brief_citations` (Deterministic Fact-Checker)**: Scans every sentence containing a number and verifies: (a) inline `[Title](https://...)` link present, (b) URL matches a loaded source verbatim, and (c) every figure appears in that cited source's text. Any failing sentence is **automatically stripped** and logged in the **Claim Audit Table**.

## Evaluation (`eval/results.csv`)
- **25 / 25 tests passing**, including **4 deliberate break tests** proving the fact-checker catches:
  1. Uncited numeric statistics (`STRIPPED_UNCITED`)
  2. Hallucinated / mangled URL slugs (`STRIPPED_BAD_URL`)
  3. Hallucinated numbers paired with real URLs (`STRIPPED_UNVERIFIED_FIGURE`)
  4. Non-HTTPS source URLs (rejected at load time)

## Testing Guide
See [`HOW_TO_TEST.md`](./HOW_TO_TEST.md) for easy steps to test with and without a Gemini API key using the untouched files in `data/user_test_files/`.
