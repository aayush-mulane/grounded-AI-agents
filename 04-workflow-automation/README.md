# Agent 4: Workflow Automation — Deterministic Tool-Use & Schema Recovery

**Proves:** **Tool-use & deterministic compute offloading**, fuzzy **schema-mismatch recovery**, strict JSON output contracts (`allow_nan=False`), **post-LLM numeric consistency verification**, and HITL approval-gated artifact export.

## Problem
Operational trackers (`.xlsx` workbooks and `.csv` exports) routinely arrive with missing cells, duplicate IDs, Excel `#VALUE!` formula errors, integer date traps (`12345`), renamed headers, and overdue pending approvals. Asking an LLM to audit raw rows directly causes silent row omissions and hallucinated totals.

## 5-Tool Deterministic Compute Architecture
All workbook inspection, schema recovery, row-level validation, and INR financial arithmetic run in deterministic Python (`pandas` + `openpyxl`), while Gemini synthesizes only a validated Pydantic `StatusNote` from a compact PII-scrubbed summary—followed by a deterministic post-LLM numeric consistency check and 3-tier automatic API failover:

1. **`inspect_spreadsheet(file_path, sheet_name)`:** Supports multi-sheet `.xlsx`, `.xlsm`, and `.csv` with graceful error codes for missing, empty, corrupted, or unsupported files.
2. **`resolve_column_mapping(columns)`:** Performs fuzzy alias recovery for renamed headers (e.g., `Txn_ID` → `record_id`, `Total_INR` → `amount_inr`) and logs transparent schema-recovery warnings.
3. **`flag_exceptions(...)`:** Enforces 9 configurable deterministic rules (`MISSING_REQUIRED_FIELD`, `DUPLICATE_ID`, `INVALID_DATE` with anti-epoch guard, `FUTURE_DATE`, `NON_NUMERIC_AMOUNT` with `NaN`/`Inf` guard, `NEGATIVE_OR_ZERO_AMOUNT`, `AMOUNT_EXCEEDS_THRESHOLD`, `INVALID_STATUS`, `OVERDUE_PENDING`) and computes exact INR totals.
4. **`write_status_note(note, output_path, approved, dry_run)`:** Gates distribution behind human approval (`DRAFT — PENDING HUMAN APPROVAL` → `APPROVED FOR DISTRIBUTION`).
5. **`export_audit_workbook_bytes(report, review_states)`:** Generates a formatted 2-sheet `.xlsx` audit workbook (`Summary` + `Flagged_Exceptions` with human triage states).

## What Failed & How It Was Measured (v1 → v2)

| Issue Observed | Root Cause | Fix & Verification |
| :--- | :--- | :--- |
| Excel `#VALUE!` poisoned INR totals to `NaN` | `openpyxl` parsed `#VALUE!` as `NaN`; Python `float("nan")` does not raise `ValueError` | Added `math.isnan`/`math.isinf` guards + `allow_nan=False` strict JSON contract (`test_13`, `test_17`, `test_27`) |
| Bare integer dates (`12345`) coerced to `1970-01-01` | Naive datetime parsers treat integers as Unix epoch offsets | Rejected digit-only and boolean strings in `_parse_date` (`test_26`) |
| Potential LLM row-number or status drift | Unchecked LLM prose could invent a row number or claim `ALL_CLEAR` despite high-severity flags | Added `verify_status_note_consistency()` to auto-revert on numeric drift (`test_28`, `test_29`) |
| **Eval Score (`eval/results.csv`)** | 32-case regression & 1,000-row stress suite | **32 / 32 PASSED** |

### Known Hard Failure Boundaries (Documented Honestly)
See [`eval/hard_failure_cases.md`](./eval/hard_failure_cases.md) for 5 documented boundary cases (merged multi-row headers, currency symbols like `₹12,500`, ambiguous `DD/MM` vs `MM/DD` dates, semantic duplicates with different IDs, and uncached Excel formulas).

## Testing Guide
See [`HOW_TO_TEST.md`](./HOW_TO_TEST.md) for step-by-step evaluation instructions.
