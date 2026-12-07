"""Generate realistic 150-row .xlsx & .csv datasets plus 5 edge-case test spreadsheets."""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent
EDGE_DIR = DATA_DIR / "edge_case_sheets"
EDGE_DIR.mkdir(parents=True, exist_ok=True)


def generate_all() -> None:
    rng = random.Random(42)
    ref_date = datetime(2026, 12, 1)

    departments = ["IT", "COMPS", "EXTC", "AI-DS", "Admin"]
    categories = ["Lab Equipment", "Cloud Credits", "Workshop", "Software License", "Stationery", "Travel"]
    statuses = ["Approved", "Approved", "Approved", "Pending", "Rejected", "Under Review"]

    rows = []
    for i in range(1, 151):
        dt = ref_date - timedelta(days=rng.randint(1, 25))
        status = rng.choice(statuses)
        amt = round(rng.uniform(800, 28000), 2)
        rows.append(
            {
                "record_id": f"EXP-2026-{i:04d}",
                "date": dt.strftime("%Y-%m-%d"),
                "department": rng.choice(departments),
                "category": rng.choice(categories),
                "amount_inr": f"{amt:.2f}",
                "status": status,
                "submitted_by": f"Faculty_{rng.randint(1, 18)}",
                "notes": "Standard department procurement",
            }
        )

    # Plant realistic, deterministic anomalies across all 8 validation rules:
    # 1. Missing required fields
    rows[4]["department"] = ""
    rows[11]["amount_inr"] = ""
    rows[19]["record_id"] = ""

    # 2. Duplicate record IDs
    rows[24]["record_id"] = rows[2]["record_id"]
    rows[51]["record_id"] = rows[10]["record_id"]

    # 3. Invalid dates & future date
    rows[30]["date"] = "32-13-2026"
    rows[38]["date"] = "TBD"
    rows[44]["date"] = "2027-02-15"  # future date

    # 4. Non-numeric Excel formula error & text amount
    rows[59]["amount_inr"] = "#VALUE!"
    rows[67]["amount_inr"] = "INR twelve thousand"

    # 5. Negative and zero amounts
    rows[74]["amount_inr"] = "-4500.00"
    rows[81]["amount_inr"] = "0"

    # 6. High-value entries (> INR 50,000 requiring HOD/Principal sign-off)
    rows[89]["amount_inr"] = "74500.00"
    rows[89]["status"] = "Pending"
    rows[95]["amount_inr"] = "125000.00"
    rows[95]["status"] = "Approved"

    # 7. Invalid status vocabulary
    rows[104]["status"] = "Paid Maybe"
    rows[112]["status"] = "Waiting HOD"

    # 8. Overdue pending (> 30 days old) + PII embedded in notes for scrubber test
    rows[120]["status"] = "Pending"
    rows[120]["date"] = (ref_date - timedelta(days=48)).strftime("%Y-%m-%d")
    rows[120]["notes"] = "Contact rahul.sharma@kjsit.edu or +91 98765 43210 for invoice"

    rows[133]["status"] = "Pending"
    rows[133]["date"] = (ref_date - timedelta(days=62)).strftime("%Y-%m-%d")

    df_main = pd.DataFrame(rows)

    # Second clean sheet inside the .xlsx workbook to verify multi-sheet selection & ALL_CLEAR
    clean_rows = [
        {
            "record_id": f"CLN-2026-{i:03d}",
            "date": (ref_date - timedelta(days=i)).strftime("%Y-%m-%d"),
            "department": departments[i % len(departments)],
            "category": categories[i % len(categories)],
            "amount_inr": f"{1500 + i * 250:.2f}",
            "status": "Approved",
            "submitted_by": f"Coordinator_{i}",
            "notes": "Verified Q4 entry",
        }
        for i in range(1, 16)
    ]
    df_clean = pd.DataFrame(clean_rows)

    # Write main .xlsx (multi-sheet) and .csv twin
    xlsx_path = DATA_DIR / "kjsit_expense_tracker.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df_main.to_excel(writer, sheet_name="Expenses_FY26", index=False)
        df_clean.to_excel(writer, sheet_name="Clean_Summary_Q4", index=False)

    csv_path = DATA_DIR / "kjsit_expense_tracker.csv"
    df_main.to_csv(csv_path, index=False)

    # Edge case 1: Renamed column headers (tests schema-mismatch recovery)
    df_renamed = pd.DataFrame(
        [
            {
                "Txn_ID": "RN-001",
                "Bill_Date": "15/11/2026",
                "Dept": "IT",
                "Total_INR": "12500",
                "Approval_Status": "Approved",
            },
            {
                "Txn_ID": "RN-002",
                "Bill_Date": "20/11/2026",
                "Dept": "AI-DS",
                "Total_INR": "-900",
                "Approval_Status": "Pending",
            },
        ]
    )
    df_renamed.to_excel(EDGE_DIR / "renamed_headers.xlsx", sheet_name="Renamed", index=False)

    # Edge case 2: Missing required columns
    df_missing = pd.DataFrame([{"record_id": "M-1", "date": "2026-11-20", "department": "IT"}])
    df_missing.to_excel(EDGE_DIR / "missing_columns.xlsx", index=False)

    # Edge case 3: Headers only, 0 data rows
    pd.DataFrame(columns=["record_id", "date", "department", "amount_inr", "status"]).to_csv(
        EDGE_DIR / "empty_rows_only_headers.csv", index=False
    )

    # Edge case 4: 0-byte empty file
    (EDGE_DIR / "zero_bytes.xlsx").write_bytes(b"")

    # Edge case 5: Corrupted Excel file (invalid zip/xml bytes)
    (EDGE_DIR / "corrupted_excel.xlsx").write_bytes(b"NOT_A_VALID_XLSX_ZIP_HEADER_12345")

    print(f"Generated datasets in {DATA_DIR}")


if __name__ == "__main__":
    generate_all()
