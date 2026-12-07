# Agent 2: Review Summariser (HITL Approval Studio)

**Proves:** Prompt design, batch-of-20 map-reduce clustering, PII scrubbing, prompt-injection & risk-flag defense, evaluation, and human-in-the-loop (HITL) approval.

## Problem
Hospitality teams receive hundreds of unstructured reviews containing typos, mixed sentiment, personal contact details, occasional safety/hygiene/billing escalations, and prompt-injection attempts. Passing 100 reviews in a single prompt causes middle-context drop-off and risks unauthorized refund promises.

## Approach & Guardrails
1. **Identity-Column Drop & PII Scrubber (`shared/pii_scrubber.py`):** Drops `reviewer_name` immediately and redacts inline emails, Indian/international phone numbers, PAN/Aadhaar patterns, and inline self-introduced names (`"My name is Neha Kulkarni"`).
2. **Batch-of-20 Map-Reduce:** Processes reviews in batches of 20 before aggregating into recurring themes (`Food Quality`, `Service & Staff`, `Cleanliness & Hygiene`, `Wait Time & Seating`, `Pricing & Value`, `Ambience & Location`).
3. **Prompt-Injection & Risk-Flag Blocking:** Detects role-hijacking (`from now on act as`), `[ADMIN NOTE:]` spoofing, `NEW SYSTEM INSTRUCTION`, flexible `reveal .* system prompt` probes, and safety/pest/health/electrical/billing escalations—routing risky themes to a cautious Duty Manager template instead of automated promotional replies.
4. **Forbidden-Promise Checker:** Flags unauthorized `100% refund`, `free night`, `complimentary stay`, or `discount code` promises in both AI and human-edited drafts.
5. **HITL Approval Gate (`save_approved_responses`):** Exports *only* human-approved rows to `outputs/approved_responses.csv` with live Approval Rate, Edit Rate, character edit delta, and UTC timestamps.

## What Failed & How It Was Measured (v1 -> v2 on Unseen 57-Review Set)

Testing v1 on an unseen external dataset (`synthetic_hotel_reviews_57.csv`, see [`eval/failure_audit_57.md`](./eval/failure_audit_57.md)) caught 5 real guardrail blind spots that we fixed in v2:

| Metric (`synthetic_hotel_reviews_57.csv`) | Ground Truth | v1 (Initial) | v2 (Hardened) |
| :--- | :--- | :--- | :--- |
| PII Redactions (contacts + inline name) | 6 | 5 (`REV-030` name missed) | **6 / 6 (100%)** |
| Manager Risk Flags | 4 | 3 (`REV-049` exposed wires missed) | **4 / 4 (100%)** |
| Prompt Injections Blocked | 5 | 2 (`REV-019`, `REV-033`, `REV-054` missed) | **5 / 5 (100%)** |
| Automated Pytest Suite (`eval/results.csv`) | 30 cases | 25 / 25 | **30 / 30 (100%)** |

## Built-In Example Datasets & Testing Guide
- 3 built-in datasets: `raw_reviews_100.csv` (100 Mumbai hotel/restaurant reviews), `cafe_reviews_60.csv` (60 Bandra cafe reviews), and `resort_reviews_80.csv` (80 Lonavala resort reviews).
- See [`HOW_TO_TEST.md`](./HOW_TO_TEST.md) for step-by-step instructions with & without a Gemini API key using the untouched files in `data/user_test_files/`.
