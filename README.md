# kjsit.agents — AI Agents Internship Portfolio

Four practical, evaluated AI agents built in a unified dark-editorial Streamlit hub with live pipeline progress feedback, shared observability (`RunTrace`), PII scrubbing, and human-in-the-loop approval gates.

## Portfolio Summary (117 / 117 Automated Tests Passing)

| # | Agent | Status | Proves | Eval Suite |
| :--- | :--- | :--- | :--- | :--- |
| 1 | [Campus FAQ Agent](./01-campus-faq-agent/README.md) | **Finalised** | Official KJSIT SY IT Scheme III syllabus, hybrid BM25+TF-IDF, 2-stage `"I don't know"` refusal, chat UI | **30 / 30 passing** (`01-campus-faq-agent/eval/results.csv`) |
| 2 | [Review Summariser](./02-review-summariser/README.md) | **Finalised (v2)** | Batch-of-20 clustering, v2 PII/risk/injection guards, separated Green/Red HITL approval queue | **30 / 30 passing** (`02-review-summariser/eval/results.csv`) |
| 3 | [Research Brief Generator](./03-research-brief-generator/README.md) | **Finalised** | Separated FactTable, sentence-level numeric + URL fact-checker, 4 break tests | **25 / 25 passing** (`03-research-brief-generator/eval/results.csv`) |
| 4 | [Workflow Automation](./04-workflow-automation/README.md) | **Finalised** | `.xlsx` + `.csv` tool use, schema recovery, post-LLM verifier, `.xlsx` audit export | **32 / 32 passing** (`04-workflow-automation/eval/results.csv`) |

## Step-by-Step Testing Guides (With & Without API Key)
- Agent 1 (Campus FAQ): [`01-campus-faq-agent/HOW_TO_TEST.md`](./01-campus-faq-agent/HOW_TO_TEST.md)
- Agent 2 (Review Summariser): [`02-review-summariser/HOW_TO_TEST.md`](./02-review-summariser/HOW_TO_TEST.md)
- Agent 3 (Research Brief): [`03-research-brief-generator/HOW_TO_TEST.md`](./03-research-brief-generator/HOW_TO_TEST.md)
- Agent 4 (Workflow Automation): [`04-workflow-automation/HOW_TO_TEST.md`](./04-workflow-automation/HOW_TO_TEST.md)

## Quick Start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
