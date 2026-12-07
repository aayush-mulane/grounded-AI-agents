# How to Test the Research Brief Generator (Step-by-Step)

This guide explains how to test the Research Brief Generator with **your own new `.json` or `.csv` source files**, both **without an API key** and **with your free Gemini API key**.

---

## Step 1: Launch the App

```bash
cd "<path-to-cloned-repo>"
source .venv/bin/activate
streamlit run app.py
```

Open `http://localhost:8501` and click the **Research Brief** tab at the top.

---

## Step 2: Test WITHOUT an API Key (Demo Mode — Free & Offline)

1. Open **⚙ Execution Settings** (top-right gear button), select **Demo Mode**, and click **Save & Continue**.
2. Under **Market Source Pack**, select **Upload your own .json or .csv source pack**.
3. Upload one of the brand-new untouched synthetic files waiting for you in:
   - `03-research-brief-generator/data/user_test_files/my_test_ai_saas_sources.json`
   - `03-research-brief-generator/data/user_test_files/my_test_fintech_sources.csv`
   - Or upload **any `.json` or `.csv` file of your own**!
4. Click **Generate Brief →**.
5. Inspect the 3 output tabs:
   - **1-Page Brief (HITL):** Read the citation-locked brief (every single number has a clickable `[Source](URL)` link), edit if needed, click **Approve & Save Brief**, or download `.md`.
   - **Claim Audit Table:** Verify every extracted numeric sentence, its cited URL, and whether it passed `url_verified` + `figure_in_source`.
   - **FactTable & Trace:** Inspect the raw extracted facts and tool-call latencies.

---

## Step 3: Test WITH a Free Gemini API Key (Live Mode)

1. Click **⚙** in the top-right corner, pick **Live Mode — Google Gemini API**, paste your free key from [Google AI Studio](https://aistudio.google.com/), and click **Test API Connection**.
2. Click **Save & Continue**, choose a source pack (or upload yours), and click **Generate Brief →**.
3. Gemini drafts a polished narrative brief from the `FactTable`, and our deterministic **Fact-Checker (`verify_brief_citations`)** automatically audits every number and URL—stripping any uncited stat or altered URL before showing the final brief.

---

## Format for Your Own Custom Source File

**Option A — `.csv` file:** Include these 6 columns:
`topic, source_id, title, url, published_date, excerpt` (every `url` must start with `https://`).

**Option B — `.json` file:**
```json
{
  "topic": "Your Market Topic (2026)",
  "sources": [
    {
      "source_id": "S1",
      "title": "Official Report Name",
      "url": "https://example.org/report",
      "published_date": "2026-02-01",
      "excerpt": "Market revenue reached USD 4.2 billion in 2026, growing 22% year-on-year."
    }
  ]
}
```
