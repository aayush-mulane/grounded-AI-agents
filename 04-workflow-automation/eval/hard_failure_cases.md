# Hard Failure & Boundary Cases — Workflow Automation Agent

Documenting where an agent genuinely fails or hits boundaries is essential for honest AI engineering. Below are five hard real-world spreadsheet edge cases that expose known limitations of our deterministic v2 pipeline, along with how each behaves today and how a v3 production system would address it.

| # | Hard Case | What Happens Today | Why It Fails / Limitation | Production v3 Fix |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Multi-row title banners & merged cells** (e.g., `"KJSIT FY26 Budget"` on Row 1, blank Row 2, actual headers on Row 3) | `inspect_spreadsheet` reads Row 1 as column headers and returns `MISSING_REQUIRED_COLUMNS` | Assumes headers always live on Row 1 (`header=0`) | Scan the first 10 rows to auto-detect the header row by alias-match density |
| **2** | **Currency symbols & accounting negatives inside amount cells** (e.g., `"₹12,500"`, `"INR 4,200"`, `"(3,000)"`) | Flagged as `NON_NUMERIC_AMOUNT` | Strict `float()` rejects currency prefixes and accounting parentheses to avoid silent misparsing | Add an opt-in non-destructive normalizer that logs `CLEANED_CURRENCY_FORMAT` while preserving raw cells |
| **3** | **Ambiguous dates (`03/04/2026`)** | Parsed day-first as **April 3, 2026** (Indian convention) | Without a locale header or ISO `YYYY-MM-DD`, US-formatted `MM/DD/YYYY` sheets silently shift by 30 days | Detect locale across the whole column (if any first token > 12 -> `DD/MM`, else warn `AMBIGUOUS_DATE_LOCALE`) |
| **4** | **Semantic duplicates with different IDs** (same department, date, and amount `INR 18,450`, but `EXP-201` vs. `EXP-202`) | Passes validation as 2 clean rows | `DUPLICATE_ID` only checks primary-key uniqueness | Add a composite-key near-duplicate check `(date, department, amount_inr)` flagged as `POTENTIAL_DUPLICATE_ENTRY` (medium) |
| **5** | **Uncached Excel formulas (`=SUM(A1:A5)`)** written by scripts without opening Excel | `openpyxl(..., data_only=True)` returns `None`, flagged as `MISSING_REQUIRED_FIELD` | `openpyxl` cannot evaluate Excel formulas; it only reads cached values saved by Excel | Read with `data_only=False` as a secondary pass to distinguish `UNCACHED_FORMULA` from truly blank cells |

All five cases are included in `data/user_test_files/my_test_hard_cases.xlsx` so you can reproduce and demonstrate them live during interviews or your 2-minute walkthrough.
