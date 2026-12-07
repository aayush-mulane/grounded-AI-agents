"""Generate brand-new synthetic user test files (saved untouched for the user to test)."""

from __future__ import annotations

from pathlib import Path
import openpyxl
import pandas as pd

OUT_DIR = Path(__file__).resolve().parent / "user_test_files"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def create_user_test_files() -> None:
    # 1. Fresh multi-sheet Excel workbook (my_test_budget_2026.xlsx)
    q1_rows = [
        {"record_id": "USR-101", "date": "2026-11-28", "department": "IT", "category": "Cloud Credits", "amount_inr": "14500", "status": "Approved", "notes": "AWS student lab"},
        {"record_id": "USR-102", "date": "2026-11-29", "department": "AI-DS", "category": "Workshop", "amount_inr": "8200", "status": "Pending", "notes": "Guest speaker honorarium"},
        {"record_id": "USR-103", "date": "2026-10-01", "department": "COMPS", "category": "Hardware", "amount_inr": "68000", "status": "Pending", "notes": "GPU workstation — overdue & high value"},
        {"record_id": "USR-104", "date": "12345", "department": "EXTC", "category": "Sensors", "amount_inr": "4500", "status": "Approved", "notes": "Anti-epoch date trap"},
        {"record_id": "USR-102", "date": "2026-11-30", "department": "AI-DS", "category": "Workshop", "amount_inr": "8200", "status": "Approved", "notes": "Duplicate ID test"},
        {"record_id": "USR-106", "date": "2026-12-01", "department": "", "category": "Stationery", "amount_inr": "-1200", "status": "Paid Cash", "notes": "Multiple stacked errors on one row"},
        {"record_id": "USR-107", "date": "2027-04-10", "department": "Admin", "category": "Software", "amount_inr": "#VALUE!", "status": "Under Review", "notes": "Contact test.user@kjsit.edu or +91 99887 76655"},
        {"record_id": "USR-108", "date": "2026-12-03", "department": "IT", "category": "Books", "amount_inr": "3900", "status": "Rejected", "notes": "Out of syllabus"},
    ]
    clean_rows = [
        {"record_id": "CLN-01", "date": "2026-11-25", "department": "IT", "category": "Lab", "amount_inr": "5000", "status": "Approved", "notes": "Clean entry 1"},
        {"record_id": "CLN-02", "date": "2026-11-26", "department": "COMPS", "category": "Lab", "amount_inr": "7500", "status": "Approved", "notes": "Clean entry 2"},
        {"record_id": "CLN-03", "date": "2026-11-27", "department": "AI-DS", "category": "Cloud", "amount_inr": "12000", "status": "Approved", "notes": "Clean entry 3"},
    ]
    with pd.ExcelWriter(OUT_DIR / "my_test_budget_2026.xlsx", engine="openpyxl") as writer:
        pd.DataFrame(q1_rows).to_excel(writer, sheet_name="Department_Spend", index=False)
        pd.DataFrame(clean_rows).to_excel(writer, sheet_name="Verified_Clean_Sheet", index=False)

    # 2. Fresh CSV with renamed column headers (my_test_expenses_2026.csv)
    csv_rows = [
        {"Txn_ID": "CSV-201", "Bill_Date": "22/11/2026", "Dept": "IT", "Total_INR": "9500", "Approval_Status": "Approved"},
        {"Txn_ID": "CSV-202", "Bill_Date": "24/11/2026", "Dept": "EXTC", "Total_INR": "0", "Approval_Status": "Pending"},
        {"Txn_ID": "CSV-203", "Bill_Date": "99/99/2026", "Dept": "COMPS", "Total_INR": "54000", "Approval_Status": "Pending"},
        {"Txn_ID": "CSV-204", "Bill_Date": "25/11/2026", "Dept": "AI-DS", "Total_INR": "15200", "Approval_Status": "Approved"},
    ]
    pd.DataFrame(csv_rows).to_csv(OUT_DIR / "my_test_expenses_2026.csv", index=False)

    # 3. Hard failure / boundary cases workbook (my_test_hard_cases.xlsx)
    wb = openpyxl.Workbook()
    # Sheet 1: Currency symbols, ambiguous dates, semantic duplicates, uncached formula
    ws1 = wb.active
    ws1.title = "Hard_Boundary_Cases"
    ws1.append(["record_id", "date", "department", "amount_inr", "status", "notes"])
    ws1.append(["HARD-01", "2026-11-20", "IT", "₹12,500", "Approved", "Currency symbol inside number"])
    ws1.append(["HARD-02", "2026-11-21", "IT", "(3,000)", "Approved", "Accounting negative parentheses"])
    ws1.append(["HARD-03", "03/04/2026", "COMPS", "8000", "Approved", "Ambiguous DD/MM vs MM/DD date"])
    ws1.append(["HARD-04", "2026-11-22", "AI-DS", "18450", "Approved", "Semantic duplicate part A"])
    ws1.append(["HARD-05", "2026-11-22", "AI-DS", "18450", "Approved", "Semantic duplicate part B (different ID)"])
    ws1.append(["HARD-06", "2026-11-23", "Admin", "=SUM(D2:D5)", "Pending", "Uncached Excel formula cell"])

    # Sheet 2: Multi-row title banner & merged cells (Row 1 title, Row 3 headers)
    ws2 = wb.create_sheet("Merged_Banner_Header")
    ws2.merge_cells("A1:E1")
    ws2["A1"] = "KJSIT DEPARTMENT EXPENSE REPORT — FY26"
    ws2.append([])
    ws2.append(["record_id", "date", "department", "amount_inr", "status"])
    ws2.append(["MRG-01", "2026-11-28", "IT", "11000", "Approved"])

    wb.save(OUT_DIR / "my_test_hard_cases.xlsx")
    print(f"Created 3 untouched user test files in {OUT_DIR}")


if __name__ == "__main__":
    create_user_test_files()
