# Agent 4: Workflow Automation (Spreadsheet Exception Flagging & Status Note Writer)

**Proves:** Deterministic tool use, strict Pydantic structured output, `.xlsx` + `.csv` parity, post-LLM verification, and graceful error handling.

## Problem
Department operations trackers (`.xlsx` workbooks and `.csv` exports) routinely arrive with missing fields, duplicate IDs, Excel `#VALUE!` formula errors, integer date traps (`12345`), renamed column headers, and overdue pending approvals. Asking an LLM to inspect raw spreadsheet rows directly leads to missed rows and arithmetic hallucinations.

## Approach & 5-Tool Architecture
All inspection, schema recovery, row-level validation, and financial arithmetic happen in deterministic Python (`pandas` + `openpyxl`), while Gemini only synthesizes a validated `StatusNote` Pydantic schema from a compact, PII-scrubbed summary—followed by a deterministic post-LLM consistency check:

1. **`inspect_spreadsheet(file_path, sheet_name)`**: Supports `.xlsx`, `.xlsm`, and `.csv`, lists worksheets in multi-sheet workbooks, and handles missing, empty, corrupted, or unsupported files without crashing.
2. **`resolve_column_mapping(columns)`**: Recovers from renamed headers (e.g., `Txn_ID` -> `record_id`, `Total_INR` -> `amount_inr`) and logs a transparent recovery warning.
3. **`flag_exceptions(...)`**: Enforces 9 configurable deterministic rules (`MISSING_REQUIRED_FIELD`, `DUPLICATE_ID`, `INVALID_DATE` with anti-epoch guard, `FUTURE_DATE`, `NON_NUMERIC_AMOUNT` with `NaN`/`Inf` guard, `NEGATIVE_OR_ZERO_AMOUNT`, `AMOUNT_EXCEEDS_THRESHOLD`, `INVALID_STATUS`, `OVERDUE_PENDING`) and computes exact INR totals.
4. **`write_status_note(note, output_path, approved, dry_run)`**: Enforces a Human-in-the-Loop approval gate (`DRAFT — PENDING HUMAN APPROVAL` vs. `APPROVED FOR DISTRIBUTION`).
5. **`export_audit_workbook_bytes(report, review_states)`**: Exports a formatted 2-sheet `.xlsx` audit workbook (`Summary` + `Flagged_Exceptions` with human triage states).

## What Failed & How It Was Measured (v1 -> v2)

| Issue Observed | Root Cause | Fix & Verification |
| :--- | :--- | :--- |
| Excel `#VALUE!` poisoned INR totals to `NaN` | `openpyxl` parsed `#VALUE!` as `NaN`; Python `float("nan")` does not raise `ValueError` | Added `math.isnan`/`math.isinf` guards + `allow_nan=False` JSON check (`test_13`, `test_17`, `test_27`) |
| Bare integer dates (`12345`) coerced to `1970-01-01` | Naive datetime parsers treat integers as Unix epoch offsets | Rejected digit-only and boolean strings in `_parse_date` (`test_26`) |
| Potential LLM row-number or status drift in Live Mode | Unchecked LLM text could invent a row number or claim `ALL_CLEAR` despite high-severity flags | Added `verify_status_note_consistency()` which auto-reverts to Python draft on drift (`test_28`, `test_29`) |
| **Eval Score (`eval/results.csv`)** | 32-case suite (including break tests & 1,000-row stress test) | **32 / 32 PASSED** |

### Known Hard Failure Boundaries (Documented Honestly)
See [`eval/hard_failure_cases.md`](./eval/hard_failure_cases.md) for 5 real-world boundary cases where this v2 agent intentionally flags or fails (merged multi-row title banners, currency symbols like `₹12,500`, ambiguous `DD/MM` vs `MM/DD` dates, semantic duplicates with different IDs, and uncached Excel formulas).

## Testing Guide
See [`HOW_TO_TEST.md`](./HOW_TO_TEST.md) for plain-English instructions on testing with and without a Gemini API key using the untouched synthetic files in `data/user_test_files/`.
