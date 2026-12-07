# 2-Minute Demo Script — Agent 4: Workflow Automation

- **0:00 – 0:25 | Problem & Happy Path**
  - Open the Streamlit hub (`streamlit run app.py`) on Tab 4.
  - Select `kjsit_expense_tracker.xlsx` (150 rows, multi-sheet), pick `Expenses_FY26`, and click **Run Workflow Agent**.
  - Point out the instant metrics (150 rows scanned, exact INR totals, prioritized exceptions table).

- **0:25 – 1:05 | Break It Live (Error Handling & Guardrails)**
  - Switch the worksheet to `Clean_Summary_Q4` → show `ALL_CLEAR` with 0 exceptions.
  - Switch input to `renamed_headers.xlsx` → show the blue **Schema Recovery** notice mapping `Txn_ID` and `Total_INR` automatically.
  - Switch input to `corrupted_excel.xlsx` (or `missing_columns.xlsx`) → show the clean structured error (`CORRUPTED_FILE` / `MISSING_REQUIRED_COLUMNS`) instead of a Python traceback.
  - Scroll to the **Draft Status Note** → point out the `DRAFT — PENDING HUMAN APPROVAL` banner and the **Approve & Save** human-in-the-loop button.

- **1:05 – 1:40 | Evaluation & Observability**
  - Expand **Agent Run Trace** to show each tool call (`inspect_spreadsheet`, `flag_exceptions`, `write_status_note`), latency in ms, and PII redaction count.
  - Briefly show terminal output of `python 04-workflow-automation/eval/run_eval.py` (`25/25 PASSED`) and `eval/results.csv`.

- **1:40 – 2:00 | Key Architectural Trade-off**
  - Explain in one sentence: *"LLMs are bad at row-by-row spreadsheet math, so I put all validation and INR totals in deterministic pandas/openpyxl tools and restrict the LLM to drafting the executive status note from a PII-scrubbed summary."*
