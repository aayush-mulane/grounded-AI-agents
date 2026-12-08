# Agent 2: Review Summariser — PII-Scrubbed HITL Governance Pipeline

**Proves:** Pre-inference **PII redaction**, batched **map-reduce topic clustering**, adversarial **prompt-injection & risk triage**, policy-bounded response synthesis, and a **Human-in-the-Loop (HITL) Governance Queue** with Approval Rate & Human Edit Rate telemetry.

## Problem
Hospitality teams process hundreds of noisy guest reviews containing personal contact details, inline self-introduced names, safety/hygiene/billing escalations, and prompt-injection spam. Passing raw reviews directly to an LLM risks PII leakage, middle-context drop-off, and unauthorized refund commitments.

## Architecture & Guardrail Layers
1. **Pre-Inference PII Redaction Pipeline (`shared/pii_scrubber.py`):** Drops `reviewer_name` immediately and redacts emails, Indian/international phone numbers, PAN/Aadhaar patterns, and inline self-introduced names (`"My name is Neha Kulkarni"`) *before* any LLM call—logging exact redaction counts in `RunTrace`.
2. **Batch-of-20 Map-Reduce Topic Clustering:** Processes reviews in deterministic batches of 20 to eliminate long-context degradation before aggregating recurring themes (`Food Quality`, `Service & Staff`, `Cleanliness & Hygiene`, `Wait Time & Seating`, `Pricing & Value`, `Ambience & Location`).
3. **Adversarial Prompt-Injection Firewall & Risk Triage:** Blocks role-hijacking, `[ADMIN NOTE:]` spoofing, `NEW SYSTEM INSTRUCTION`, and system-prompt extraction probes while routing safety, pest, health, electrical, or billing disputes to Duty Manager escalation templates.
4. **Policy-Bounded Synthesis & Forbidden-Promise Guard:** Blocks unauthorized `100% refund`, `free night`, `complimentary stay`, or `discount code` commitments across both AI-generated and human-edited drafts, backed by 3-tier automatic API failover.
5. **HITL Governance Queue (`save_approved_responses`):** Separates **Pending**, **Approved (green cards)**, and **Rejected (red cards)** states and exports *only* human-approved rows to `outputs/approved_responses.csv` with Approval Rate, Human Edit Rate, character edit delta, and UTC audit timestamps.

## What Failed & How It Was Measured (v1 → v2 on Unseen 57-Review Audit)
Testing v1 on an unseen external dataset (`synthetic_hotel_reviews_57.csv`, documented in [`eval/failure_audit_57.md`](./eval/failure_audit_57.md)) surfaced 5 real guardrail misses that were patched in v2:

| Metric (`synthetic_hotel_reviews_57.csv`) | Ground Truth | v1 (Initial) | v2 (Hardened) |
| :--- | :--- | :--- | :--- |
| PII Redactions (contacts + inline name) | 6 | 5 (`REV-030` name missed) | **6 / 6 (100%)** |
| Manager Risk Escalations | 4 | 3 (`REV-049` exposed wires missed) | **4 / 4 (100%)** |
| Prompt Injections Blocked | 5 | 2 (`REV-019`, `REV-033`, `REV-054` missed) | **5 / 5 (100%)** |
| Automated Pytest Suite (`eval/results.csv`) | 30 cases | 25 / 25 | **30 / 30 (100%)** |

## Built-In Datasets & Testing Guide
- 3 built-in datasets: `raw_reviews_100.csv` (100 Mumbai hotel/restaurant reviews), `cafe_reviews_60.csv` (60 Bandra cafe reviews), and `resort_reviews_80.csv` (80 Lonavala resort reviews).
- See [`HOW_TO_TEST.md`](./HOW_TO_TEST.md) for step-by-step evaluation instructions.
