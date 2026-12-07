"""32-case pytest evaluation suite for Agent 4: Workflow Automation (.xlsx + .csv)."""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

AGENT_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = AGENT_ROOT.parent
for p in (str(REPO_ROOT), str(AGENT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from shared.pii_scrubber import scrub_pii  # noqa: E402
from src.agent import WorkflowAutomationAgent, verify_status_note_consistency  # noqa: E402
from src.schemas import StatusNote  # noqa: E402
from src.tools import (  # noqa: E402
    ALL_RULES,
    export_audit_workbook_bytes,
    flag_exceptions,
    inspect_spreadsheet,
    resolve_column_mapping,
)

DATA_DIR = AGENT_ROOT / "data"
EDGE_DIR = DATA_DIR / "edge_case_sheets"
XLSX_FILE = DATA_DIR / "kjsit_expense_tracker.xlsx"
CSV_FILE = DATA_DIR / "kjsit_expense_tracker.csv"
REF_DATE = datetime(2026, 12, 7)


# --- 1-5: Spreadsheet Inspection (.xlsx & .csv) ---

def test_01_inspect_xlsx_detects_multiple_sheets():
    res = inspect_spreadsheet(str(XLSX_FILE))
    assert res.is_valid is True
    assert res.file_format == ".xlsx"
    assert res.sheet_names == ["Expenses_FY26", "Clean_Summary_Q4"]
    assert res.active_sheet == "Expenses_FY26"
    assert res.row_count == 150


def test_02_inspect_xlsx_explicit_second_sheet():
    res = inspect_spreadsheet(str(XLSX_FILE), sheet_name="Clean_Summary_Q4")
    assert res.is_valid is True
    assert res.active_sheet == "Clean_Summary_Q4"
    assert res.row_count == 15


def test_03_inspect_csv_valid():
    res = inspect_spreadsheet(str(CSV_FILE))
    assert res.is_valid is True
    assert res.file_format == ".csv"
    assert res.row_count == 150


def test_04_inspect_missing_file_graceful_error():
    res = inspect_spreadsheet(str(DATA_DIR / "does_not_exist.xlsx"))
    assert res.is_valid is False
    assert res.error_code == "FILE_NOT_FOUND"


def test_05_inspect_unsupported_extension_rejected(tmp_path):
    bad = tmp_path / "report.pdf"
    bad.write_text("dummy", encoding="utf-8")
    res = inspect_spreadsheet(str(bad))
    assert res.is_valid is False
    assert res.error_code == "UNSUPPORTED_FORMAT"


# --- 6-10: Edge-Case & Corrupted File Error Handling ---

def test_06_inspect_zero_byte_xlsx():
    res = inspect_spreadsheet(str(EDGE_DIR / "zero_bytes.xlsx"))
    assert res.is_valid is False
    assert res.error_code == "EMPTY_FILE"


def test_07_inspect_corrupted_xlsx():
    res = inspect_spreadsheet(str(EDGE_DIR / "corrupted_excel.xlsx"))
    assert res.is_valid is False
    assert res.error_code == "CORRUPTED_FILE"


def test_08_inspect_headers_only_zero_rows():
    res = inspect_spreadsheet(str(EDGE_DIR / "empty_rows_only_headers.csv"))
    assert res.is_valid is False
    assert res.error_code == "NO_DATA_ROWS"


def test_09_inspect_missing_required_columns():
    res = inspect_spreadsheet(str(EDGE_DIR / "missing_columns.xlsx"))
    assert res.is_valid is False
    assert res.error_code == "MISSING_REQUIRED_COLUMNS"
    assert "amount_inr" in res.missing_required_fields
    assert "status" in res.missing_required_fields


def test_10_inspect_invalid_sheet_name():
    res = inspect_spreadsheet(str(XLSX_FILE), sheet_name="NonExistentSheet")
    assert res.is_valid is False
    assert res.error_code == "SHEET_OR_CONTENT_ERROR"
    assert "Expenses_FY26" in (res.error_message or "")


# --- 11-12: Schema-Mismatch Recovery ---

def test_11_resolve_column_mapping_recovers_aliases():
    mapping, missing, warnings = resolve_column_mapping(
        ["Txn_ID", "Bill_Date", "Dept", "Total_INR", "Approval_Status"]
    )
    assert missing == []
    assert mapping["record_id"] == "Txn_ID"
    assert mapping["amount_inr"] == "Total_INR"
    assert len(warnings) == 5


def test_12_agent_recovers_renamed_headers_xlsx():
    agent = WorkflowAutomationAgent(mode="demo")
    result = agent.run(str(EDGE_DIR / "renamed_headers.xlsx"), dry_run=True, reference_date=REF_DATE)
    assert result.success is True
    assert result.inspection is not None and len(result.inspection.warnings) > 0
    assert result.exception_report is not None
    assert result.exception_report.by_rule.get("NEGATIVE_OR_ZERO_AMOUNT") == 1


# --- 13-20: Deterministic Exception Rules & .xlsx/.csv Parity ---

def test_13_xlsx_and_csv_produce_identical_reports():
    rep_xlsx = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    rep_csv = flag_exceptions(str(CSV_FILE), reference_date=REF_DATE)
    assert rep_xlsx.total_rows == rep_csv.total_rows == 150
    assert rep_xlsx.total_exceptions == rep_csv.total_exceptions
    assert rep_xlsx.by_rule == rep_csv.by_rule
    assert rep_xlsx.financial_summary == rep_csv.financial_summary


def test_14_detects_missing_required_fields():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    assert rep.by_rule.get("MISSING_REQUIRED_FIELD") == 3


def test_15_detects_duplicate_ids():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    assert rep.by_rule.get("DUPLICATE_ID") == 2


def test_16_detects_invalid_and_future_dates():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    assert rep.by_rule.get("INVALID_DATE") == 2
    assert rep.by_rule.get("FUTURE_DATE") == 1


def test_17_detects_non_numeric_and_negative_amounts():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    assert rep.by_rule.get("NON_NUMERIC_AMOUNT") == 2
    assert rep.by_rule.get("NEGATIVE_OR_ZERO_AMOUNT") == 2


def test_18_detects_high_value_threshold():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", max_amount_inr=50000.0, reference_date=REF_DATE)
    assert rep.by_rule.get("AMOUNT_EXCEEDS_THRESHOLD") == 2
    assert rep.financial_summary.flagged_high_value_count == 2


def test_19_detects_invalid_status_and_overdue_pending():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    assert rep.by_rule.get("INVALID_STATUS") == 2
    assert rep.by_rule.get("OVERDUE_PENDING", 0) >= 2


def test_20_clean_sheet_returns_all_clear():
    agent = WorkflowAutomationAgent(mode="demo")
    res = agent.run(str(XLSX_FILE), sheet_name="Clean_Summary_Q4", dry_run=True, reference_date=REF_DATE)
    assert res.success is True
    assert res.exception_report is not None and res.exception_report.total_exceptions == 0
    assert res.status_note is not None and res.status_note.overall_status == "ALL_CLEAR"


# --- 21-25: HITL Approval Gate, PII Scrubbing, Fallback & Observability ---

def test_21_dry_run_does_not_write_to_disk(tmp_path):
    out_file = tmp_path / "should_not_exist.md"
    agent = WorkflowAutomationAgent(mode="demo")
    res = agent.run(str(XLSX_FILE), output_path=str(out_file), dry_run=True, reference_date=REF_DATE)
    assert res.success is True
    assert res.output_path is None
    assert not out_file.exists()
    assert "DRAFT — PENDING HUMAN APPROVAL" in (res.draft_markdown or "")


def test_22_unapproved_save_marks_draft_banner(tmp_path):
    out_file = tmp_path / "draft_note.md"
    agent = WorkflowAutomationAgent(mode="demo")
    res = agent.run(str(XLSX_FILE), output_path=str(out_file), dry_run=False, approved=False, reference_date=REF_DATE)
    assert res.success is True
    assert out_file.exists()
    assert "DRAFT — PENDING HUMAN APPROVAL" in out_file.read_text(encoding="utf-8")


def test_23_approved_save_marks_approved_banner(tmp_path):
    out_file = tmp_path / "approved_note.md"
    agent = WorkflowAutomationAgent(mode="demo")
    res = agent.run(str(XLSX_FILE), output_path=str(out_file), dry_run=False, approved=True, reference_date=REF_DATE)
    assert res.success is True
    assert out_file.exists()
    assert "APPROVED FOR DISTRIBUTION" in out_file.read_text(encoding="utf-8")


def test_24_pii_scrubber_strips_email_and_phone():
    raw = "Email rahul.sharma@kjsit.edu or call +91 98765 43210, PAN ABCDE1234F."
    scrubbed = scrub_pii(raw)
    assert "rahul.sharma@kjsit.edu" not in scrubbed.scrubbed_text
    assert "98765 43210" not in scrubbed.scrubbed_text
    assert "ABCDE1234F" not in scrubbed.scrubbed_text
    assert scrubbed.total_redactions == 3


def test_25_live_mode_without_key_recovers_gracefully_and_logs_trace():
    agent = WorkflowAutomationAgent(mode="live", api_key="")
    res = agent.run(str(XLSX_FILE), dry_run=True, reference_date=REF_DATE)
    assert res.success is True
    assert res.status_note is not None
    assert res.trace["retries"] == 1
    assert any("fell back" in w.lower() for w in res.trace["warnings"])
    tool_names = [t["tool_name"] for t in res.trace["tool_calls"]]
    assert {"inspect_spreadsheet", "flag_exceptions", "write_status_note"}.issubset(set(tool_names))


# --- 26-32: Competitive Hardening (Anti-Epoch, allow_nan=False, Break Tests, Stress, .xlsx Export) ---

def test_26_anti_epoch_numeric_date_rejected(tmp_path):
    p = tmp_path / "epoch_trap.csv"
    pd.DataFrame(
        [
            {"record_id": "E-1", "date": "12345", "department": "IT", "amount_inr": "1000", "status": "Approved"},
            {"record_id": "E-2", "date": "True", "department": "IT", "amount_inr": "1000", "status": "Approved"},
        ]
    ).to_csv(p, index=False)
    rep = flag_exceptions(str(p), reference_date=REF_DATE)
    assert rep.by_rule.get("INVALID_DATE") == 2


def test_27_strict_json_contract_allow_nan_false():
    agent = WorkflowAutomationAgent(mode="demo")
    res = agent.run(str(XLSX_FILE), dry_run=True, reference_date=REF_DATE)
    serialized = json.dumps(res.model_dump(), allow_nan=False)
    assert '"success": true' in serialized


def test_28_break_test_consistency_verifier_catches_hallucinated_row():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    bad_note = StatusNote(
        title="Audit",
        date="2026-12-07",
        source_file=str(XLSX_FILE),
        overall_status="ACTION_REQUIRED",
        executive_summary="Critical issue found on Row 999.",
        top_exceptions=["Row 999 has an invented error."],
    )
    ok, violations = verify_status_note_consistency(bad_note, rep)
    assert ok is False
    assert any("999" in v for v in violations)


def test_29_break_test_consistency_verifier_catches_false_all_clear():
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    bad_note = StatusNote(
        title="Audit",
        date="2026-12-07",
        source_file=str(XLSX_FILE),
        overall_status="ALL_CLEAR",
        executive_summary="Everything looks fine.",
    )
    ok, violations = verify_status_note_consistency(bad_note, rep)
    assert ok is False
    assert any("ALL_CLEAR" in v for v in violations)


def test_30_configurable_rule_toggles_disable_overdue():
    reduced_rules = ALL_RULES - {"OVERDUE_PENDING", "AMOUNT_EXCEEDS_THRESHOLD"}
    rep = flag_exceptions(
        str(XLSX_FILE),
        sheet_name="Expenses_FY26",
        enabled_rules=reduced_rules,
        reference_date=REF_DATE,
    )
    assert "OVERDUE_PENDING" not in rep.by_rule
    assert "AMOUNT_EXCEEDS_THRESHOLD" not in rep.by_rule


def test_31_export_audit_workbook_xlsx_valid(tmp_path):
    rep = flag_exceptions(str(XLSX_FILE), sheet_name="Expenses_FY26", reference_date=REF_DATE)
    raw_bytes = export_audit_workbook_bytes(rep)
    out_xlsx = tmp_path / "audit_export.xlsx"
    out_xlsx.write_bytes(raw_bytes)
    wb = openpyxl.load_workbook(out_xlsx)
    assert wb.sheetnames == ["Summary", "Flagged_Exceptions"]
    assert wb["Flagged_Exceptions"].max_row == rep.total_exceptions + 1
    wb.close()


def test_32_stress_test_1000_rows_fast(tmp_path):
    big_csv = tmp_path / "stress_1000.csv"
    df = pd.DataFrame(
        [
            {
                "record_id": f"STR-{i:04d}",
                "date": "2026-11-25",
                "department": "IT",
                "amount_inr": "2500.00",
                "status": "Approved",
            }
            for i in range(1, 1001)
        ]
    )
    df.to_csv(big_csv, index=False)
    t0 = time.perf_counter()
    rep = flag_exceptions(str(big_csv), reference_date=REF_DATE)
    elapsed = time.perf_counter() - t0
    assert rep.total_rows == 1000
    assert rep.total_exceptions == 0
    assert elapsed < 1.5
