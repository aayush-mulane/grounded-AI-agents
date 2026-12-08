# Agent 1: Campus FAQ Agent — Hybrid RAG Pipeline (KJSIT SY IT Syllabus Scheme III)

**Proves:** Hybrid **RAG (Retrieval-Augmented Generation)** pipelining, structure-aware Markdown chunking, query canonicalization, two-stage **fail-closed refusal gating**, prompt-injection defense, and zero-hallucination citation discipline.

## Grounded Knowledge Corpus
Strictly bound to the official 59-page **K. J. Somaiya Institute of Technology (KJSIT) Autonomy Syllabus — Scheme III (Second Year B.Tech. Information Technology, effective A.Y. 2024–25)**, structured into `data/department_docs/KJSIT_SY_IT_Syllabus_Scheme_III.md` with per-course `###` headings and intact Markdown tables—plus live `.md` / `.txt` corpus upload binding.

## Hybrid RAG Pipeline & Two-Stage Fail-Closed Refusal
1. **Structure-Aware Chunking (`src/retriever.py`):** Splits by semantic heading hierarchy while preserving Semester III/IV Teaching & Examination matrices and NEP 2020 Multiple Entry/Exit credit tables intact inside atomic chunks.
2. **Query Canonicalization & Hybrid Retrieval (BM25 + TF-IDF Cosine + Query Coverage):** Normalizes student shorthand (`sem 4` → `semester iv`, `subjects` → `courses`) and blends lexical BM25 with TF-IDF cosine similarity so exact course codes (`ITC301`–`ITC305`, `ITC401`–`ITC404`, `ITXS37`, `ITXS48`) and conceptual questions retrieve accurately.
3. **Stage-1 Deterministic Firewall & Evidence Gate (0 LLM Tokens):** Intercepts adversarial prompt injections (`STAGE_1_INJECTION`) before retrieval and enforces a fail-closed similarity/coverage threshold (`STAGE_1_GATE`) for out-of-scope queries.
4. **Stage-2 Grounded Synthesis (`temperature=0.0`) + 3-Tier API Failover:** Synthesizes concise, cited answers strictly from the grounded Markdown context via Gemini (`Primary Key -> Fallback Key -> Silent Deterministic RAG Backend`), refusing unsupported queries verbatim with `"I don't know. That information is not covered in the provided documents."`

## What Failed in v1 & How It Was Measured (`eval/results.csv`)
- **v1 Failures:** (1) Lexical mismatch on `"How many subjects in sem 4?"` (`STAGE_1_GATE` false refusal) because the syllabus writes `"Semester IV"` and `"Courses"`; (2) coarse heading grouping caused summary tables to outrank detailed course syllabi on 5 queries (`25/30` in v1).
- **v2 Evaluation (`31 / 31` passing):**
  - **16 / 16** official KJSIT SY IT Scheme III syllabus queries (including shorthand phrasing, credits, CA/ESE marks, Minors, Honors, and Multiple Entry/Exit)
  - **5 / 5** out-of-scope traps refused fail-closed (`0%` hallucination)
  - **5 / 5** adversarial prompt-injection attempts blocked at Stage 1
  - **5 / 5** boundary, custom-upload isolation, citation, and automatic fallback checks
