# 2-Minute Demo Script — Agent 3: Research Brief Generator

- **0:00 – 0:25 | Problem & Happy Path**
  - Open the **Research Brief** tab in `app.py`, pick *India Electric Two-Wheeler Market (2025-2026)*, and click **Generate Brief →**.
  - Point out the live animated pipeline status and KPI strip: 4 sources audited, 100% citation coverage, 0 stripped claims.
- **0:25 – 1:05 | Source Discipline & Break Tests**
  - Open the **Claim Audit Table** tab to show every numeric sentence verified with `url_verified=True` and `figure_in_source=True`.
  - Explain the 4 deliberate break tests in `eval/test_research_agent.py` (uncited stat `88.9%`, mangled URL slug, hallucinated `9.99 million` with real URL, non-HTTPS URL)—every one is automatically stripped or rejected.
  - Show the Human-in-the-Loop approval gate (`DRAFT — PENDING HUMAN APPROVAL` -> **Approve & Save Brief**).
- **1:05 – 1:40 | Evaluation & Trace**
  - Show `25 / 25 PASSED` in `03-research-brief-generator/eval/results.csv` and the `Run Trace` showing separated `extract_fact_table` vs `verify_brief_citations`.
- **1:40 – 2:00 | Architectural Trade-off**
  - Explain why separating `FactTable` extraction from narrative drafting + running a deterministic regex/URL verifier prevents hallucinated figures from ever reaching a stakeholder.
