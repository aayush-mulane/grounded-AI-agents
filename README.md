# kjsit.agents — AI Agents Internship Portfolio

> **Live Demo:** [**grounded-ai-agents.streamlit.app**](https://grounded-ai-agents.streamlit.app/)
> Four practical, evaluated AI agents built in a unified Streamlit hub with shared observability (`RunTrace`), PII scrubbing, source grounding, and human-in-the-loop approval gates.

## Portfolio Summary

| # | Agent | Proves | Eval Suite (v1 → v2 & Recorded Failures) | Video Demo |
| :--- | :--- | :--- | :--- | :--- |
| 1 | [Campus FAQ Agent](./01-campus-faq-agent/README.md) | Grounding, retrieval, strict `"I don't know"` refusal on KJSIT SY IT Syllabus (Scheme III) | **v1: 25/30** (failed on `"How many subjects in sem 4?"` lexical mismatch & 5 course-detail chunks) → **v2: 31/31** ([`results.csv`](./01-campus-faq-agent/eval/results.csv)) | [Watch 2-Min Demo](https://youtube.com) *(link pending)* |
| 2 | [Review Summariser](./02-review-summariser/README.md) | Prompt design, batch-of-20 evaluation, PII scrubbing & Human-in-the-Loop approval | **v1 unseen audit: 5 misses** (1 risk flag, 3 novel injections, 1 inline name in `REV-030`) → **v2: 30/30** ([`results.csv`](./02-review-summariser/eval/results.csv) · [`failure_audit_57.md`](./02-review-summariser/eval/failure_audit_57.md)) | [Watch 2-Min Demo](https://youtube.com) *(link pending)* |
| 3 | [Research Brief Generator](./03-research-brief-generator/README.md) | Source discipline, separated `FactTable` extraction & sentence-level fact-checking | **v1: rounded stats & uncited secondary claims** → **v2: 25/25** incl. 4 break tests ([`results.csv`](./03-research-brief-generator/eval/results.csv)) | [Watch 2-Min Demo](https://youtube.com) *(link pending)* |
| 4 | [Workflow Automation](./04-workflow-automation/README.md) | `.xlsx` + `.csv` tool use, schema recovery, structured output & error handling | **v1: 1970 epoch dates, `NaN` JSON crashes, renamed headers** → **v2: 32/32** ([`results.csv`](./04-workflow-automation/eval/results.csv) · [`hard_failure_cases.md`](./04-workflow-automation/eval/hard_failure_cases.md)) | [Watch 2-Min Demo](https://youtube.com) *(link pending)* |

---

## Short Write-Up per Project

### 1. Campus FAQ Agent (`01-campus-faq-agent/`)
- **The Problem:** Students and faculty regularly hunt through 50+ page autonomy syllabus PDFs for course codes, credits, CA/ESE marks, and Multiple Exit rules. Standard chatbots either hallucinate answers from generic university knowledge or fall for prompt injections.
- **The Approach:** Converted the official 59-page **KJSIT Second Year B.Tech. IT Autonomy Syllabus (Scheme III)** into structured Markdown (`KJSIT_SY_IT_Syllabus_Scheme_III.md`) with per-course subheadings and intact Markdown tables. Built a website-style chat interface powered by Google Gemini (`temperature=0.0`) bound strictly to the Markdown corpus (or any user-uploaded `.md`/`.txt` file), paired with a deterministic prompt-injection firewall and hybrid BM25 + TF-IDF evidence scoring.
- **What Failed (v1 & Known Limitations):**
  1. *Lexical mismatch failure:* Asking `"How many subjects in sem 4?"` failed in v1 (`STAGE_1_GATE`, score `0.287`) because the syllabus writes `"Semester IV"` and `"Courses"`, not `"sem 4"` or `"subjects"`. Fixed by adding student-shorthand normalization (`sem 4` → `semester iv`, `subjects` → `courses`) and passing full grounded Markdown context to Gemini in Live Mode.
  2. *Chunk-ranking failure (25/30 in v1):* Grouping all courses under one `## Semester III Course Details` heading caused the shorter summary table to outrank detailed course syllabi on 5 queries (`ITC302`, `ITC303`, `ITXS37`, `ITC402`, `ITC404`). Fixed by promoting every course to its own `###` heading.
  3. *Known residual limitation:* Requires a Live Gemini API key (free tier rate limits apply); scanned image-only PDFs are not accepted directly and must be converted to `.md`/`.txt`.
- **How It Was Measured:** 31-case test suite ([`eval/results.csv`](./01-campus-faq-agent/eval/results.csv)) covering 16 in-syllabus questions (including `"How many subjects in sem 4?"`), 5 out-of-scope refusal traps, 5 prompt-injection attempts, and 5 boundary/custom-upload checks.

### 2. Review Summariser (`02-review-summariser/`)
- **The Problem:** Hospitality managers receive hundreds of unstructured guest reviews containing personal phone numbers, emails, names, legal/safety complaints, and occasional prompt-injection spam. Feeding raw reviews directly to an LLM risks leaking PII or auto-promising unauthorized refunds.
- **The Approach:** Processes reviews in deterministic batches of 20, drops identity columns, scrubs emails/phones/inline names before any LLM call, flags safety/billing escalations, blocks prompt injections, drafts policy-checked theme responses, and routes every reply through a Human-in-the-Loop queue separated into **Pending**, **Approved (green)**, and **Rejected (red)** states with CSV export.
- **What Failed (v1 & Known Limitations):**
  1. *Unseen-dataset audit failure (5 misses on `synthetic_hotel_reviews_57.csv`):* When tested against a brand-new 57-review hotel file, v1 missed **1 risk flag**, **3 novel prompt-injection phrasings**, and **1 inline self-introduced guest name** (`REV-030`). All 5 misses are documented in [`eval/failure_audit_57.md`](./02-review-summariser/eval/failure_audit_57.md) and patched in v2.
  2. *Known residual limitation:* Heavy sarcasm using positive surface words (e.g., *"Oh wonderful, love waiting 90 minutes for lukewarm soup"*) can still occasionally mis-bucket during offline keyword clustering without an LLM.
- **How It Was Measured:** 30-case pytest suite ([`eval/results.csv`](./02-review-summariser/eval/results.csv)) verifying PII zero-leakage, risk/injection detection, forbidden-promise blocking, HITL approval/edit rate tracking, and multi-dataset consistency across 3 built-in review sets (100, 60, and 80 reviews).

### 3. Research Brief Generator (`03-research-brief-generator/`)
- **The Problem:** Asking an LLM to write a 1-page market brief directly from articles frequently produces rounded statistics, uncited claims, or subtly mangled URLs.
- **The Approach:** Split the pipeline into three strict stages: (1) HTTPS source validation, (2) deterministic extraction of verbatim numeric facts into a `FactTable`, and (3) 1-page brief drafting followed by an automated sentence-level `fact_checker.py` that verifies every numeric claim and URL against the `FactTable`, stripping unverified stats and appending a Claim Audit Table before human approval.
- **What Failed (v1 & Known Limitations):**
  1. *v1 hallucinated/rounded figures & broken URLs:* Early prompt-only drafts rounded `27.6%` to `~28%`, dropped citations on secondary figures, or altered URL slugs. Four deliberate break tests were added to verify the fact-checker catches and strips every injected uncited stat, mismatched figure, or dead/altered URL.
  2. *Known residual limitation:* Qualitative claims phrased without numerals—or a statistic split across two sentences—are not caught by deterministic numeric-regex auditing alone and still require human review in the HITL box.
- **How It Was Measured:** 25-case evaluation suite ([`eval/results.csv`](./03-research-brief-generator/eval/results.csv)) across 3 Indian market source packs (EV 2W, Quick Commerce, UPI) measuring Citation Coverage %, Stripped Claims, and 4 adversarial break tests.

### 4. Workflow Automation Agent (`04-workflow-automation/`)
- **The Problem:** Department expense trackers arrive as messy multi-sheet `.xlsx` or `.csv` files with renamed columns, duplicate IDs, negative/missing amounts, malformed dates, and overdue approvals—where pure LLM prompting hallucinates totals and misses rows.
- **The Approach:** Built deterministic `pandas` + `openpyxl` tools (`inspect_spreadsheet`, `flag_exceptions`, `write_status_note`, `export_audit_workbook_bytes`) that perform exact INR calculations, auto-recover renamed headers via fuzzy alias mapping, flag 9 exception classes, verify post-LLM status-note numbers against deterministic ground truth, and gate saving behind human approval.
- **What Failed (v1 & Known Limitations):**
  1. *Real v1 edge-case crashes (`eval/hard_failure_cases.md`):* Malformed numeric dates silently converted to `1970-01-01` (Unix epoch bug); `NaN`/`Inf` cells broke strict JSON serialization (`allow_nan=False`); renamed headers caused unhandled `KeyError` crashes; and multi-sheet `.xlsx` workbooks ignored non-default tabs. All four were fixed with explicit guards in v2.
  2. *Known residual limitation:* Spreadsheets with merged-cell multi-row headers or password-protected `.xlsx` workbooks cannot be auto-parsed and must be unmerged/decrypted before upload.
- **How It Was Measured:** 32-case evaluation suite ([`eval/results.csv`](./04-workflow-automation/eval/results.csv)) covering `.xlsx`/`.csv` parity, schema recovery, anti-epoch and `NaN`/`Inf` guards, corrupted-file recovery, and post-LLM numeric consistency checks.

---

## Evidence of Checking & Responsible Use
- **Full Evidence Log (Right & Wrong Answers Recorded):** See [`EVIDENCE_OF_CHECKING.md`](./EVIDENCE_OF_CHECKING.md) for the consolidated table of recorded v1 failures, v2 fixes, known residual edge cases, and links to every raw evaluation CSV.
- **Responsible Use Across All 4 Agents:**
  - *No personal data in prompts:* `shared/pii_scrubber.py` strips emails, phone numbers, and inline personal names before any LLM call and logs the redaction count in `RunTrace`.
  - *Sources cited:* Campus FAQ cites exact syllabus section headings; Research Brief enforces inline `[Source](URL)` links on every numeric claim.
  - *Human approval gate:* Review Summariser, Research Brief, and Workflow Automation never auto-publish or overwrite outputs until explicitly approved by a human in the UI.

## Step-by-Step Testing Guides (With & Without API Key)
- Agent 1 (Campus FAQ — Live API required): [`01-campus-faq-agent/HOW_TO_TEST.md`](./01-campus-faq-agent/HOW_TO_TEST.md)
- Agent 2 (Review Summariser): [`02-review-summariser/HOW_TO_TEST.md`](./02-review-summariser/HOW_TO_TEST.md)
- Agent 3 (Research Brief): [`03-research-brief-generator/HOW_TO_TEST.md`](./03-research-brief-generator/HOW_TO_TEST.md)
- Agent 4 (Workflow Automation): [`04-workflow-automation/HOW_TO_TEST.md`](./04-workflow-automation/HOW_TO_TEST.md)

## Quick Start (Local)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
