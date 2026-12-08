<h1 align="center">⚡ kjsit.agents — Grounded AI Agents Studio</h1>

<p align="center">
  <strong>Production-grade Hybrid RAG pipelines, deterministic tool-use agents, PII-scrubbed governance, and citation-audited workflows.</strong>
</p>

<h2 align="center">
  🚀 <a href="https://grounded-ai-agents.streamlit.app/">Launch Live Demo — grounded-ai-agents.streamlit.app</a>
</h2>

<p align="center">
  <img src="./assets/badges-strip.svg" alt="Hybrid RAG + Tool-Use · Google Gemini Flash · 3-Tier Auto Failover · 118/118 Evals Passing · PII Guard + HITL · KJSIT IT" width="760" />
</p>

<p align="center">
  <a href="#-about-the-studio">About</a> &nbsp;·&nbsp;
  <a href="#-portfolio-at-a-glance">Portfolio at a Glance</a> &nbsp;·&nbsp;
  <a href="#gui-showcase">GUI Showcase</a> &nbsp;·&nbsp;
  <a href="#project-details-writeup">Project Writeups</a> &nbsp;·&nbsp;
  <a href="#evidence-of-checking--responsible-use">Evidence of Checking</a> &nbsp;·&nbsp;
  <a href="#quick-start--deployment">Quick Start</a>
</p>

---

## 🔬 About the Studio

Welcome to **kjsit.agents** — an evaluation-driven AI engineering internship portfolio built for the **Department of Information Technology, K. J. Somaiya Institute of Engineering and Information Technology (KJSIT), Sion, Mumbai**.

Rather than shipping thin prompt wrappers, all four agents run inside a unified Streamlit studio backed by a shared engineering core: **Hybrid RAG pipelining**, **deterministic tool-use compute**, **pre-inference PII redaction**, **adversarial prompt-injection firewalls**, **automated sentence-level claim auditing**, **Human-in-the-Loop (HITL) governance queues**, **unified `RunTrace` observability**, and **3-tier automatic API failover** (`Primary Gemini Key` → `Fallback Gemini Key` → `Silent Deterministic Backend`).

---

## 📊 Portfolio at a Glance

<p align="center">
  <img src="./assets/portfolio-glance.svg" alt="Portfolio at a Glance — 4 Agents, 118/118 Evals, 4 Responsible AI Layers, 3-Tier Failover" width="88%" />
</p>

| # | Agent | Core Architecture | Eval Suite (v1 → v2 & Recorded Failures) | Video Demo |
| :--- | :--- | :--- | :--- | :--- |
| 1 | [Campus FAQ Agent](./01-campus-faq-agent/README.md) | **Hybrid RAG Pipeline** (BM25 + TF-IDF), structure-aware Markdown chunking & two-stage **fail-closed refusal** | **v1: 25/30** (lexical mismatch on `"How many subjects in sem 4?"` & 5 chunk-ranking misses) → **v2: 31/31** ([`results.csv`](./01-campus-faq-agent/eval/results.csv)) | [Watch 2-Min Demo](https://youtu.be/2iDfyFREcGY) |
| 2 | [Review Summariser](./02-review-summariser/README.md) | **Pre-Inference PII Redaction**, Batch-20 map-reduce topic clustering, injection defense & **HITL Governance Queue** | **v1 unseen audit: 5 misses** (1 risk flag, 3 novel injections, 1 inline name in `REV-030`) → **v2: 30/30** ([`results.csv`](./02-review-summariser/eval/results.csv) · [`failure_audit_57.md`](./02-review-summariser/eval/failure_audit_57.md)) | [Watch 2-Min Demo](https://youtu.be/wAwzQ_sP_OQ) |
| 3 | [Research Brief Generator](./03-research-brief-generator/README.md) | **Decoupled `FactTable` Extraction**, source-isolated synthesis & **sentence-level claim/citation auditor** | **v1: rounded stats & uncited secondary claims** → **v2: 25/25** incl. 4 adversarial break tests ([`results.csv`](./03-research-brief-generator/eval/results.csv)) | [Watch 2-Min Demo](https://youtu.be/lXZRJkTK4CU) |
| 4 | [Workflow Automation](./04-workflow-automation/README.md) | **Deterministic Tool-Use Compute** (`pandas`/`openpyxl`), fuzzy **schema recovery**, strict JSON contract & post-LLM verifier | **v1: 1970 epoch dates, `NaN` JSON crashes, renamed headers** → **v2: 32/32** ([`results.csv`](./04-workflow-automation/eval/results.csv) · [`hard_failure_cases.md`](./04-workflow-automation/eval/hard_failure_cases.md)) | [Watch 2-Min Demo](https://youtu.be/GqAnAP4Ki3U) |

---

## GUI Showcase

<table>
  <tr>
    <td width="50%">
      <strong>01 · Campus FAQ Agent (Hybrid RAG Chat)</strong><br />
      <sub>Source-bound KJSIT Syllabus chat UI with quick-ask chips, custom <code>.md</code>/<code>.txt</code> corpus binding, and fail-closed refusal.</sub><br /><br />
      <img src="./assets/gui-agent1-faq.png" alt="Campus FAQ Agent GUI" width="100%" />
    </td>
    <td width="50%">
      <strong>02 · Review Summariser (HITL Governance Queue)</strong><br />
      <sub>Pre-inference PII redaction, risk/injection alerts, and separated green Approved / red Rejected cards with CSV audit export.</sub><br /><br />
      <img src="./assets/gui-agent2-reviews.png" alt="Review Summariser GUI" width="100%" />
    </td>
  </tr>
  <tr>
    <td width="50%">
      <strong>03 · Research Brief Generator (Claim Audit Table)</strong><br />
      <sub>Decoupled <code>FactTable</code> extraction with 100% inline citation verification and automated hallucination stripping.</sub><br /><br />
      <img src="./assets/gui-agent3-brief.png" alt="Research Brief Generator GUI" width="100%" />
    </td>
    <td width="50%">
      <strong>04 · Workflow Automation (Exception Triage & Export)</strong><br />
      <sub>Deterministic multi-sheet <code>.xlsx</code>/<code>.csv</code> auditing with severity filtering, schema recovery, and formatted workbook export.</sub><br /><br />
      <img src="./assets/gui-agent4-workflow.png" alt="Workflow Automation GUI" width="100%" />
    </td>
  </tr>
</table>

---

## Project Details Writeup

### 1. Campus FAQ Agent — Hybrid RAG Pipeline (`01-campus-faq-agent/`)
- **The Problem:** Students and faculty regularly search 50+ page autonomy syllabus PDFs for course codes, credits, CA/ESE weightages, and NEP 2020 Multiple Exit rules. Naive chatbots hallucinate policies from pretraining memory or succumb to prompt injections.
- **The Approach:** Built a full **Hybrid RAG (Retrieval-Augmented Generation) Pipeline** grounded strictly in the official 59-page **KJSIT Second Year B.Tech. IT Autonomy Syllabus (Scheme III)** (`KJSIT_SY_IT_Syllabus_Scheme_III.md`)—or any uploaded `.md`/`.txt` corpus. Uses **structure-aware Markdown chunking** (keeping syllabus tables atomic under per-course `###` headings), **query canonicalization** (`sem 4` → `semester iv`, `subjects` → `courses`), **hybrid BM25 + TF-IDF evidence scoring**, a **deterministic prompt-injection firewall**, and **two-stage fail-closed refusal gating** (`temperature=0.0`) backed by 3-tier automatic API failover.
- **What Failed (v1 & Known Limitations):**
  1. *Lexical mismatch failure:* `"How many subjects in sem 4?"` failed in v1 (`STAGE_1_GATE`, score `0.287`) because the syllabus uses `"Semester IV"` and `"Courses"`. Fixed via query canonicalization and full grounded Markdown context in live RAG synthesis.
  2. *Chunk-ranking failure (`25/30` in v1):* Grouping all courses under one `## Semester III Course Details` header let summary tables outrank detailed syllabi on 5 queries (`ITC302`, `ITC303`, `ITXS37`, `ITC402`, `ITC404`). Fixed by promoting every course to its own `###` chunk boundary.
  3. *Known residual limitation:* Scanned image-only PDFs must be OCR'd into `.md`/`.txt` before upload; when both live Gemini API keys exhaust quota, the pipeline gracefully degrades to deterministic BM25+TF-IDF excerpt retrieval.
- **How It Was Measured:** 31-case automated evaluation suite ([`eval/results.csv`](./01-campus-faq-agent/eval/results.csv)) covering 16 in-syllabus questions, 5 out-of-scope refusal traps (`0%` hallucination), 5 prompt-injection attempts, and 5 boundary/custom-upload isolation checks.

### 2. Review Summariser — PII-Scrubbed HITL Governance (`02-review-summariser/`)
- **The Problem:** Hospitality managers receive hundreds of unstructured guest reviews containing personal phone numbers, emails, inline names, safety/billing escalations, and prompt-injection spam. Passing raw batches directly to an LLM risks PII leakage and unauthorized refund promises.
- **The Approach:** Implements a **Pre-Inference PII Redaction Pipeline** (`shared/pii_scrubber.py`) that strips identity columns and scrubs contacts/inline names before any LLM call, followed by **Batch-of-20 map-reduce topic clustering**, an **adversarial prompt-injection firewall**, policy-bounded reply synthesis with a **forbidden-promise guardrail**, and a **Human-in-the-Loop (HITL) Governance Queue** separating **Pending**, **Approved (green)**, and **Rejected (red)** cards with Approval Rate and Human Edit Rate telemetry.
- **What Failed (v1 & Known Limitations):**
  1. *Unseen-dataset audit failure (5 misses on `synthetic_hotel_reviews_57.csv`):* Testing v1 on a brand-new 57-review file exposed **1 missed risk flag**, **3 novel prompt-injection phrasings**, and **1 inline self-introduced guest name** (`REV-030`). All 5 misses are documented in [`eval/failure_audit_57.md`](./02-review-summariser/eval/failure_audit_57.md) and patched in v2.
  2. *Known residual limitation:* Heavy sarcasm using positive surface words (e.g., *"Oh wonderful, love waiting 90 minutes for lukewarm soup"*) can occasionally mis-bucket during deterministic fallback clustering without live LLM semantics.
- **How It Was Measured:** 30-case pytest suite ([`eval/results.csv`](./02-review-summariser/eval/results.csv)) verifying zero PII leakage, risk/injection defense, forbidden-promise blocking, HITL approval/edit rate tracking, and multi-dataset consistency across 3 built-in review sets (100, 60, and 80 reviews).

### 3. Research Brief Generator — Decoupled FactTable & Claim Auditing (`03-research-brief-generator/`)
- **The Problem:** End-to-end LLM brief generation routinely rounds statistics (`27.6%` → `~28%`), drops citations on secondary numbers, or subtly mangles source URLs.
- **The Approach:** Uses a **Decoupled Fact-Extraction & Synthesis Architecture**: (1) HTTPS source validation, (2) deterministic extraction of verbatim figures into a structured `FactTable`, (3) source-isolated 1-page brief synthesis, and (4) an automated **sentence-level claim & citation auditor** (`fact_checker.py`) that verifies every numeric claim and URL verbatim, **auto-stripping hallucinations** and appending a Claim Audit Table before human sign-off.
- **What Failed (v1 & Known Limitations):**
  1. *v1 rounded figures & mangled URLs:* Early prompt-only drafts rounded stats and dropped citations. Four adversarial break tests were added to verify the auditor strips every injected uncited figure, mismatched number, or altered URL slug.
  2. *Known residual limitation:* Purely qualitative claims without numerals—or a statistic split across two sentences—still rely on final human verification in the HITL box.
- **How It Was Measured:** 25-case evaluation suite ([`eval/results.csv`](./03-research-brief-generator/eval/results.csv)) across 3 Indian market source packs (EV 2W, Quick Commerce, UPI) measuring Citation Coverage %, Stripped Claims, and 4 adversarial break tests.

### 4. Workflow Automation — Deterministic Tool-Use & Schema Recovery (`04-workflow-automation/`)
- **The Problem:** Department expense trackers arrive as messy multi-sheet `.xlsx` or `.csv` files with renamed columns, duplicate IDs, negative/missing amounts, malformed dates, and overdue approvals—where pure LLM prompting hallucinates arithmetic and misses rows.
- **The Approach:** Implements a **Deterministic Tool-Use Compute Architecture** (`pandas` + `openpyxl`: `inspect_spreadsheet`, `resolve_column_mapping`, `flag_exceptions`, `write_status_note`, `export_audit_workbook_bytes`) that executes exact INR arithmetic off-LLM, auto-recovers renamed headers via **fuzzy schema mapping**, enforces 9 exception rules, verifies post-LLM status-note counts against deterministic ground truth (**post-LLM numeric consistency gate**), and gates artifact saving behind HITL approval.
- **What Failed (v1 & Known Limitations):**
  1. *Real v1 edge-case crashes (`eval/hard_failure_cases.md`):* Numeric date strings coerced to `1970-01-01` (Unix epoch bug); `NaN`/`Inf` cells broke strict JSON serialization (`allow_nan=False`); renamed headers caused unhandled `KeyError` crashes; and multi-sheet workbooks ignored non-default tabs. All four were fixed with explicit guards in v2.
  2. *Known residual limitation:* Spreadsheets with merged-cell multi-row headers or password-protected `.xlsx` workbooks must be unmerged/decrypted before upload.
- **How It Was Measured:** 32-case evaluation suite ([`eval/results.csv`](./04-workflow-automation/eval/results.csv)) covering `.xlsx`/`.csv` parity, schema recovery, anti-epoch and `NaN`/`Inf` guards, corrupted-file recovery, 1,000-row stress testing, and post-LLM consistency verification.

---

## Evidence of Checking & Responsible Use
- **Full Evidence Log (Right & Wrong Answers Recorded):** See [`EVIDENCE_OF_CHECKING.md`](./EVIDENCE_OF_CHECKING.md) for the consolidated table of v1 failures, v2 fixes, known residual boundaries, and links to every raw eval CSV.
- **Four Responsible AI Safeguards Enforced Across All Agents:**
  1. *Pre-Inference PII Redaction:* `shared/pii_scrubber.py` strips emails, phone numbers, and inline personal names before any LLM call and logs exact redaction counts in `RunTrace`.
  2. *Strict Citation & Grounding:* Campus FAQ cites exact syllabus section headings; Research Brief enforces inline `[Source](URL)` verification on every numeric claim.
  3. *Fail-Closed Refusal & Injection Defense:* Out-of-scope queries and prompt injections are intercepted fail-closed without hallucinating.
  4. *Human-in-the-Loop (HITL) Approval Gates:* No reply, brief, or status note is published or exported without explicit human sign-off.

## Step-by-Step Testing Guides
- Agent 1 (Campus FAQ — Hybrid RAG): [`01-campus-faq-agent/HOW_TO_TEST.md`](./01-campus-faq-agent/HOW_TO_TEST.md)
- Agent 2 (Review Summariser): [`02-review-summariser/HOW_TO_TEST.md`](./02-review-summariser/HOW_TO_TEST.md)
- Agent 3 (Research Brief): [`03-research-brief-generator/HOW_TO_TEST.md`](./03-research-brief-generator/HOW_TO_TEST.md)
- Agent 4 (Workflow Automation): [`04-workflow-automation/HOW_TO_TEST.md`](./04-workflow-automation/HOW_TO_TEST.md)

---

## Quick Start & Deployment

### Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### 3-Tier API Failover Configuration (Streamlit Secrets / `.env`)
Configure primary and fallback Gemini API keys in `.streamlit/secrets.toml` (gitignored) or **Streamlit Community Cloud → App Settings → Secrets**:
```toml
GEMINI_API_KEY = "your_primary_gemini_api_key"
GEMINI_API_KEY_FALLBACK = "your_fallback_gemini_api_key"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```
If the primary key hits quota or rate limits, `shared/llm_client.py` automatically fails over to `GEMINI_API_KEY_FALLBACK`—and if both keys are unavailable, silently degrades to the deterministic offline backend with zero user-facing disruption.
