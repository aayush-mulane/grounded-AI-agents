# How to Test the Workflow Automation Agent (Step-by-Step)

This guide explains—in plain English—how to test the Workflow Automation Agent with **your own new `.xlsx` or `.csv` files**, both **without an API key** and **with a free Google Gemini API key**.

---

## Step 1: Start the App

Open **Terminal** on your Mac and run these 3 commands:

```bash
cd "<path-to-cloned-repo>"
source .venv/bin/activate
streamlit run app.py
```

Your browser will open automatically at `http://localhost:8501`.

---

## Step 2: Test WITHOUT an API Key (Demo Mode — Completely Free & Offline)

1. When the page first opens, the **Execution Settings** popup appears automatically.
2. Keep **Demo Mode — Offline deterministic tools (no API key required)** selected and click **Save & Continue**.
   - *(Tip: You can reopen Execution Settings anytime by clicking the **⚙** gear button in the top-right corner.)*
3. Make sure you are on the **Workflow Automation** tab.
4. Under **Spreadsheet Source**, choose **Upload custom .xlsx or .csv file**.
5. Click **Browse files** and pick one of the brand-new untested files we created for you in:
   - `04-workflow-automation/data/user_test_files/my_test_budget_2026.xlsx` *(multi-sheet Excel workbook)*
   - `04-workflow-automation/data/user_test_files/my_test_expenses_2026.csv` *(CSV with renamed column headers)*
   - `04-workflow-automation/data/user_test_files/my_test_hard_cases.xlsx` *(hard boundary/failure cases)*
   - Or upload **any `.xlsx` or `.csv` file of your own**!
6. If your `.xlsx` file has more than one sheet, a **Worksheet** dropdown will appear—pick the sheet you want to audit.
7. Click **Run Audit**.
8. Explore the 3 result tabs:
   - **Exceptions & Triage:** Filter by severity, change any row's **Review State** (`Approved`, `Escalated`, `Resolved`, etc.), and click **Export Formatted Audit Workbook (.xlsx)**.
   - **Status Note (HITL):** Edit the draft note if needed, then click **Approve & Save Draft** (or download `.md`).
   - **Run Trace & JSON:** Inspect every tool call, latency in milliseconds, PII redactions, and the strict JSON output.

---

## Step 3: Test WITH a Free Gemini API Key (Live Mode)

### Get a Free Key (No Credit Card Needed)
1. Go to [Google AI Studio](https://aistudio.google.com/) and sign in with your Google account.
2. Click **Get API key** -> **Create API key** and copy the key (starts with `AIza...`).

### Run Live Mode in the Browser UI
1. Click the **⚙** gear icon in the top-right corner of the app.
2. Select **Live Mode — Google Gemini API**.
3. Paste your `AIza...` key into **Gemini API Key**.
4. Keep **Model** set to `gemini-3.5-flash-lite` (15 requests/min, ~500/day free).
5. Click **Save & Continue**.
6. Upload your file and click **Run Audit**.
7. Open the **Status Note (HITL)** tab and toggle **Compare Deterministic Python Draft vs. AI Draft** to see Gemini's executive polish side by side with the Python baseline (and verify in **Run Trace** that zero PII was sent and the post-LLM consistency check passed).

---

## Step 4: Test via Command Line (Optional)

**Without API (Demo Mode):**
```bash
python 04-workflow-automation/src/main.py \
  --file "04-workflow-automation/data/user_test_files/my_test_budget_2026.xlsx" \
  --dry-run
```

**With API (Live Mode):**
First copy `.env.example` to `.env` and paste your `GEMINI_API_KEY`, then run:
```bash
python 04-workflow-automation/src/main.py \
  --file "04-workflow-automation/data/user_test_files/my_test_budget_2026.xlsx" \
  --mode live \
  --output "04-workflow-automation/outputs/my_test_note.md"
```

---

## Creating Your Own Custom Test File

Your `.xlsx` or `.csv` file just needs **5 required columns** (exact names or any supported alias):

| Required Field | Accepted Column Header Aliases |
| :--- | :--- |
| Record ID | `record_id`, `expense_id`, `txn_id`, `transaction_id`, `id`, `ref_id` |
| Date | `date`, `expense_date`, `txn_date`, `bill_date`, `submitted_date` |
| Department | `department`, `dept`, `division`, `unit`, `team` |
| Amount (INR) | `amount_inr`, `amount`, `total_inr`, `cost_inr`, `cost`, `total` |
| Status | `status`, `approval_status`, `state`, `review_status` |

Try deliberately breaking your file (delete a required column, put `-500` in amount, put `12345` in date, or duplicate an ID) to watch the agent flag or recover gracefully!
