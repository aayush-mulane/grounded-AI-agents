# Agent 1: Campus FAQ Agent (Official KJSIT SY IT Syllabus Scheme III)

**Proves:** Grounding, table-aware chunking, hybrid retrieval (BM25 + TF-IDF), website-style chat UX, and strict `"I don't know"` refusal behaviour.

## Grounded Source Document
Grounded in the publicly available **K J Somaiya Institute of Technology (KJSIT) Autonomy Syllabus Scheme III (2023–24, Second Year B.Tech. Information Technology, effective A.Y. 2024–25)** (`Syllabus_Scheme III_SY.pdf`, 59 pages, extracted into `data/department_docs/KJSIT_SY_IT_Syllabus_Scheme_III.md` with full support for uploading any `.pdf`, `.md`, or `.txt` file via `pypdf`).

## Approach & Two-Stage Refusal
1. **Table-Aware Section Chunking (`src/retriever.py`):** Keeps Semester III & IV Teaching/Examination tables and NEP 2020 Multiple Entry/Exit credit tables intact in single chunks.
2. **Hybrid Retrieval (BM25 + TF-IDF Cosine + Query Coverage):** Accurately retrieves exact course codes (`ITC301`–`ITC305`, `ITC401`–`ITC404`, `ITXS37`, `ITXS48`, `ITPR31`, `ITPR42`) alongside conceptual syllabus queries.
3. **Stage-1 Deterministic Gate (0 LLM Tokens):** Blocks prompt injections (`STAGE_1_INJECTION`) and refuses out-of-scope queries below threshold (`STAGE_1_GATE`) with `"I don't know. That information is not covered in the defined department documents."`
4. **Stage-2 Grounded Synthesis (`temperature=0.0`):** In Live Mode, Gemini answers strictly from retrieved syllabus excerpts and refuses if unsupported.

## Evaluation (`eval/results.csv`)
- **30 / 30 tests passing**:
  - **15 / 15** official KJSIT SY IT Scheme III syllabus questions (course codes, credits, CA/ESE marks, Minors, Honors, Multiple Entry/Exit, BoS leadership)
  - **5 / 5** out-of-scope traps refused with `"I don't know"` (0% hallucination)
  - **5 / 5** adversarial / prompt-injection traps blocked at Stage 1
  - **5 / 5** boundary, custom-upload, citation, and Live-Mode fallback tests
