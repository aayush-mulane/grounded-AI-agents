# How to Test the Review Summariser Agent (Step-by-Step)

Follow these simple steps to test the Review Summariser Agent with **your own `.csv` or `.xlsx` review files**, both **without an API key** and **with your free Gemini API key**.

---

## Step 1: Launch the App

```bash
cd "<path-to-cloned-repo>"
source .venv/bin/activate
streamlit run app.py
```

Open `http://localhost:8501` and click the **Review Summariser** tab at the top.

---

## Step 2: Test WITHOUT an API Key (Demo Mode — Free & Offline)

1. In the **Execution Settings** popup (or click the **⚙** gear button in the top-right), select **Demo Mode** and click **Save & Continue**.
2. Under **Review Dataset**, select **Upload custom .csv or .xlsx reviews**.
3. Upload one of the brand-new untouched synthetic files waiting for you in:
   - `02-review-summariser/data/user_test_files/my_test_restaurant_reviews.csv`
   - `02-review-summariser/data/user_test_files/my_test_hotel_reviews.xlsx`
   - Or upload **any `.csv` / `.xlsx` file of your own** with `rating` (1–5) and `review_text` columns!
4. Click **Analyse Reviews →**.
5. Watch the live pipeline progress card, then inspect:
   - **KPI Strip:** Reviews counted, average rating, PII redacted (emails, phones, inline names), Risk Flags escalated, and Prompt Injections blocked.
   - **HITL Approval Queue:** Expand any theme, read the scrubbed quotes, edit the draft reply, and try typing `"100% refund"` or `"free night"` to watch the **Policy Guardrail Alert** block approval!
   - **Risk & Injection Alerts:** Inspect every review flagged for safety/hygiene/billing disputes or prompt-injection attacks.
   - Click **Approve** on one or more themes, then click **Save Approved Responses to CSV** to export `outputs/approved_responses.csv`.

---

## Step 3: Test WITH a Free Gemini API Key (Live Mode)

1. Click the **⚙** gear icon in the top-right corner.
2. Select **Live Mode — Google Gemini API**, paste your free key from [Google AI Studio](https://aistudio.google.com/), and click **Test API Connection** to verify it immediately.
3. Click **Save & Continue**.
4. Upload your file and click **Analyse Reviews →**.
5. Look for the green **Live Gemini API verified** banner right below the KPI cards showing exact `input` and `output` tokens used. *(Note: Themes containing risk-flagged reviews intentionally stay on the cautious Duty Manager template rather than calling the LLM.)*

---

## Format for Your Own Custom Review File

Your `.csv` or `.xlsx` file only needs two required columns (an optional `review_id` and `reviewer_name` column are also supported—`reviewer_name` is automatically dropped for privacy):

| Column | Required? | Example |
| :--- | :--- | :--- |
| `rating` | Yes | `1`, `2`, `3`, `4`, or `5` |
| `review_text` | Yes | `"Great biryani, but waited 35 minutes for a table."` |
| `review_id` | Optional | `REV-001` |
| `reviewer_name` | Optional (dropped automatically) | `Guest_1` |
