"""Deterministic spreadsheet tools (.xlsx and .csv) for Workflow Automation Agent."""

from __future__ import annotations

import io
import math
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd

from shared.pii_scrubber import scrub_pii
from .schemas import (
    ExceptionItem,
    ExceptionReport,
    FinancialSummary,
    SpreadsheetInspection,
    StatusNote,
)

# Canonical schema fields and accepted header aliases for schema-mismatch recovery
COLUMN_ALIASES: Dict[str, List[str]] = {
    "record_id": ["record_id", "expense_id", "txn_id", "transaction_id", "id", "ref_id", "entry_id"],
    "date": ["date", "expense_date", "txn_date", "submitted_date", "created_at", "bill_date"],
    "department": ["department", "dept", "division", "unit", "team"],
    "category": ["category", "expense_type", "type", "head", "budget_head"],
    "amount_inr": ["amount_inr", "amount", "total_inr", "cost_inr", "cost", "total", "value_inr"],
    "status": ["status", "approval_status", "state", "review_status"],
    "submitted_by": ["submitted_by", "requester", "owner", "employee", "staff_name"],
    "notes": ["notes", "remarks", "description", "comments", "reason"],
}

REQUIRED_FIELDS = ["record_id", "date", "department", "amount_inr", "status"]
ALLOWED_STATUSES = {"approved", "pending", "rejected", "under review"}
SUPPORTED_EXTENSIONS = {".xlsx", ".xlsm", ".csv"}

ALL_RULES: Set[str] = {
    "MISSING_REQUIRED_FIELD",
    "DUPLICATE_ID",
    "INVALID_DATE",
    "FUTURE_DATE",
    "NON_NUMERIC_AMOUNT",
    "NEGATIVE_OR_ZERO_AMOUNT",
    "AMOUNT_EXCEEDS_THRESHOLD",
    "INVALID_STATUS",
    "OVERDUE_PENDING",
}


def _normalize_header(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def resolve_column_mapping(columns: List[str]) -> Tuple[Dict[str, str], List[str], List[str]]:
    """
    Tool 2: Map raw spreadsheet headers to canonical schema fields.

    Returns (mapping: canonical -> raw_column_name, missing_required_fields, warnings).
    """
    normalized_to_raw = {_normalize_header(c): str(c) for c in columns}
    mapping: Dict[str, str] = {}
    warnings: List[str] = []

    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in normalized_to_raw:
                raw_col = normalized_to_raw[alias]
                mapping[canonical] = raw_col
                if _normalize_header(raw_col) != canonical:
                    warnings.append(
                        f"Schema recovery: mapped column '{raw_col}' -> '{canonical}'."
                    )
                break

    missing = [f for f in REQUIRED_FIELDS if f not in mapping]
    return mapping, missing, warnings


def _load_dataframe(
    file_path: str, sheet_name: Optional[str] = None
) -> Tuple[pd.DataFrame, str, List[str], Optional[str]]:
    """Internal helper to load .xlsx/.xlsm or .csv as string-preserving DataFrame."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".csv":
        df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)
        return df, ext, ["CSV"], "CSV"

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet_names = list(wb.sheetnames)
    wb.close()

    if not sheet_names:
        raise ValueError("Workbook contains zero worksheets.")

    if sheet_name is not None:
        if sheet_name not in sheet_names:
            raise ValueError(
                f"Sheet '{sheet_name}' not found. Available sheets: {', '.join(sheet_names)}"
            )
        active = sheet_name
    else:
        active = sheet_names[0]

    df = pd.read_excel(
        path,
        sheet_name=active,
        engine="openpyxl",
        dtype=str,
        keep_default_na=False,
    )
    return df, ext, sheet_names, active


def inspect_spreadsheet(file_path: str, sheet_name: Optional[str] = None) -> SpreadsheetInspection:
    """
    Tool 1: Inspect a .xlsx or .csv file, validate its structure, list sheets, and map columns.
    Never raises unhandled exceptions; always returns a structured SpreadsheetInspection.
    """
    path = Path(file_path)
    ext = path.suffix.lower() if path.suffix else "unknown"

    if not path.exists() or not path.is_file():
        return SpreadsheetInspection(
            file_path=str(path),
            file_format=ext,
            is_valid=False,
            error_code="FILE_NOT_FOUND",
            error_message=f"File does not exist: {path}",
        )

    if ext not in SUPPORTED_EXTENSIONS:
        return SpreadsheetInspection(
            file_path=str(path),
            file_format=ext,
            is_valid=False,
            error_code="UNSUPPORTED_FORMAT",
            error_message=f"Unsupported file format '{ext}'. Supported formats: .xlsx, .xlsm, .csv.",
        )

    if path.stat().st_size == 0:
        return SpreadsheetInspection(
            file_path=str(path),
            file_format=ext,
            is_valid=False,
            error_code="EMPTY_FILE",
            error_message=f"File is empty (0 bytes): {path.name}",
        )

    try:
        df, fmt, sheet_names, active_sheet = _load_dataframe(str(path), sheet_name=sheet_name)
    except ValueError as exc:
        return SpreadsheetInspection(
            file_path=str(path),
            file_format=ext,
            is_valid=False,
            error_code="SHEET_OR_CONTENT_ERROR",
            error_message=str(exc),
        )
    except Exception as exc:
        return SpreadsheetInspection(
            file_path=str(path),
            file_format=ext,
            is_valid=False,
            error_code="CORRUPTED_FILE",
            error_message=f"Could not read {ext} file '{path.name}': {exc}",
        )

    columns = [str(c).strip() for c in df.columns.tolist()]
    if len(df) == 0:
        return SpreadsheetInspection(
            file_path=str(path),
            file_format=fmt,
            is_valid=False,
            sheet_names=sheet_names,
            active_sheet=active_sheet,
            row_count=0,
            columns=columns,
            error_code="NO_DATA_ROWS",
            error_message=f"Spreadsheet '{path.name}' (sheet: {active_sheet}) has headers but 0 data rows.",
        )

    mapping, missing, warnings = resolve_column_mapping(columns)
    if missing:
        return SpreadsheetInspection(
            file_path=str(path),
            file_format=fmt,
            is_valid=False,
            sheet_names=sheet_names,
            active_sheet=active_sheet,
            row_count=len(df),
            columns=columns,
            column_mapping=mapping,
            missing_required_fields=missing,
            warnings=warnings,
            error_code="MISSING_REQUIRED_COLUMNS",
            error_message=(
                f"Missing required column(s): {', '.join(missing)}. "
                f"Found columns: {', '.join(columns)}."
            ),
        )

    return SpreadsheetInspection(
        file_path=str(path),
        file_format=fmt,
        is_valid=True,
        sheet_names=sheet_names,
        active_sheet=active_sheet,
        row_count=len(df),
        columns=columns,
        column_mapping=mapping,
        missing_required_fields=[],
        warnings=warnings,
    )


def _parse_date(raw: str) -> Optional[datetime]:
    """
    Parse common ISO and Indian (DD/MM/YYYY, DD-MM-YYYY) date strings.
    Explicitly rejects bare numeric/boolean strings (anti-epoch trap: '12345' != 1970-01-01).
    """
    cleaned = raw.strip()
    if not cleaned:
        return None
    # Anti-epoch numeric/boolean guard
    if cleaned.lower() in {"true", "false", "nan", "nat", "none"}:
        return None
    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", cleaned):
        return None

    for fmt in (
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d-%b-%Y",
        "%Y/%m/%d",
    ):
        try:
            dt = datetime.strptime(cleaned, fmt)
            if 1990 <= dt.year <= 2100:
                return dt
        except ValueError:
            continue
    return None


def flag_exceptions(
    file_path: str,
    sheet_name: Optional[str] = None,
    column_map: Optional[Dict[str, str]] = None,
    max_amount_inr: float = 50000.0,
    overdue_days: int = 30,
    enabled_rules: Optional[Set[str]] = None,
    reference_date: Optional[datetime] = None,
) -> ExceptionReport:
    """
    Tool 3: Deterministically scan every row of a .xlsx or .csv file and flag exceptions.
    Supports configurable rule toggles and computes exact financial totals in Python.
    """
    active_rules = ALL_RULES if enabled_rules is None else set(enabled_rules)
    ref_date = reference_date or datetime.now()
    df, _, _, active_sheet = _load_dataframe(file_path, sheet_name=sheet_name)

    if column_map is None:
        column_map, missing, _ = resolve_column_mapping([str(c).strip() for c in df.columns])
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}")

    df.columns = [str(c).strip() for c in df.columns]

    id_col = column_map["record_id"]
    date_col = column_map["date"]
    dept_col = column_map["department"]
    amt_col = column_map["amount_inr"]
    status_col = column_map["status"]

    exceptions: List[ExceptionItem] = []
    seen_ids: Dict[str, int] = {}
    rows_with_issues = set()

    total_valid_amt = 0.0
    approved_amt = 0.0
    pending_amt = 0.0
    rejected_amt = 0.0
    high_val_count = 0
    dept_totals: Dict[str, float] = {}

    for idx, row in df.iterrows():
        excel_row = int(idx) + 2  # Header is row 1, first data row is row 2
        raw_id = str(row.get(id_col, "")).strip()
        record_id = raw_id if raw_id else f"ROW_{excel_row}"
        raw_date = str(row.get(date_col, "")).strip()
        raw_dept = str(row.get(dept_col, "")).strip()
        raw_amt = str(row.get(amt_col, "")).strip()
        raw_status = str(row.get(status_col, "")).strip()

        def add_exc(col: str, rule: str, severity: str, obs: str, action: str) -> None:
            if rule not in active_rules:
                return
            scrubbed = scrub_pii(obs).scrubbed_text
            exceptions.append(
                ExceptionItem(
                    row_number=excel_row,
                    record_id=record_id,
                    column=col,
                    rule_violated=rule,
                    severity=severity,  # type: ignore[arg-type]
                    observed_value=scrubbed if scrubbed else "<EMPTY>",
                    suggested_action=action,
                )
            )
            rows_with_issues.add(excel_row)

        # 1. Missing required fields
        for _, col_name, val in [
            ("record_id", id_col, raw_id),
            ("date", date_col, raw_date),
            ("department", dept_col, raw_dept),
            ("amount_inr", amt_col, raw_amt),
            ("status", status_col, raw_status),
        ]:
            if not val:
                add_exc(
                    col_name,
                    "MISSING_REQUIRED_FIELD",
                    "high",
                    "<EMPTY>",
                    f"Populate missing '{col_name}' value before processing.",
                )

        # 2. Duplicate record ID (case- and whitespace-normalized)
        if raw_id:
            norm_id = raw_id.upper()
            if norm_id in seen_ids:
                add_exc(
                    id_col,
                    "DUPLICATE_ID",
                    "high",
                    raw_id,
                    f"Verify duplicate entry (first seen at row {seen_ids[norm_id]}) and remove or renumber.",
                )
            else:
                seen_ids[norm_id] = excel_row

        # 3. Date validity & future date check (anti-epoch safe)
        parsed_date = _parse_date(raw_date) if raw_date else None
        if raw_date and parsed_date is None:
            add_exc(
                date_col,
                "INVALID_DATE",
                "high",
                raw_date,
                "Convert date to standard YYYY-MM-DD format.",
            )
        elif parsed_date is not None and parsed_date > (ref_date + timedelta(days=1)):
            add_exc(
                date_col,
                "FUTURE_DATE",
                "medium",
                raw_date,
                "Confirm whether this future-dated entry is a typo or a scheduled commitment.",
            )

        # 4 & 5 & 6. Amount validation (strict NaN/Inf protection)
        parsed_amt: Optional[float] = None
        if raw_amt:
            try:
                candidate = float(raw_amt.replace(",", ""))
                if math.isnan(candidate) or math.isinf(candidate):
                    raise ValueError("NaN or Inf is not a valid currency amount")
                parsed_amt = candidate
            except ValueError:
                add_exc(
                    amt_col,
                    "NON_NUMERIC_AMOUNT",
                    "high",
                    raw_amt,
                    "Replace non-numeric text or Excel formula error with a valid numeric INR value.",
                )

        if parsed_amt is not None:
            if parsed_amt <= 0:
                add_exc(
                    amt_col,
                    "NEGATIVE_OR_ZERO_AMOUNT",
                    "high",
                    str(parsed_amt),
                    "Confirm if this is a refund/credit note or correct the negative/zero amount.",
                )
            else:
                total_valid_amt += parsed_amt
                if raw_dept:
                    dept_totals[raw_dept] = round(dept_totals.get(raw_dept, 0.0) + parsed_amt, 2)
                norm_status = raw_status.lower()
                if norm_status == "approved":
                    approved_amt += parsed_amt
                elif norm_status == "pending":
                    pending_amt += parsed_amt
                elif norm_status == "rejected":
                    rejected_amt += parsed_amt

                if parsed_amt > max_amount_inr:
                    high_val_count += 1
                    add_exc(
                        amt_col,
                        "AMOUNT_EXCEEDS_THRESHOLD",
                        "medium",
                        f"INR {parsed_amt:,.2f}",
                        f"Route for HOD/Principal secondary sign-off (exceeds INR {max_amount_inr:,.0f}).",
                    )

        # 7. Status vocabulary validation
        if raw_status and raw_status.lower() not in ALLOWED_STATUSES:
            add_exc(
                status_col,
                "INVALID_STATUS",
                "medium",
                raw_status,
                "Update status to one of: Approved, Pending, Rejected, Under Review.",
            )

        # 8. Overdue pending item
        if raw_status.lower() == "pending" and parsed_date is not None:
            age_days = (ref_date - parsed_date).days
            if age_days > overdue_days:
                add_exc(
                    status_col,
                    "OVERDUE_PENDING",
                    "low",
                    f"Pending ({age_days} days)",
                    f"Follow up with approver; pending more than {overdue_days} days.",
                )

    by_severity: Dict[str, int] = {"high": 0, "medium": 0, "low": 0}
    by_rule: Dict[str, int] = {}
    for exc in exceptions:
        by_severity[exc.severity] = by_severity.get(exc.severity, 0) + 1
        by_rule[exc.rule_violated] = by_rule.get(exc.rule_violated, 0) + 1

    summary = FinancialSummary(
        total_valid_amount_inr=round(total_valid_amt, 2),
        approved_amount_inr=round(approved_amt, 2),
        pending_amount_inr=round(pending_amt, 2),
        rejected_amount_inr=round(rejected_amt, 2),
        flagged_high_value_count=high_val_count,
        department_totals_inr=dict(sorted(dept_totals.items())),
    )

    total_rows = len(df)
    return ExceptionReport(
        file_path=str(file_path),
        sheet_name=active_sheet,
        total_rows=total_rows,
        clean_rows=total_rows - len(rows_with_issues),
        rows_with_exceptions=len(rows_with_issues),
        total_exceptions=len(exceptions),
        by_severity=by_severity,
        by_rule=dict(sorted(by_rule.items(), key=lambda kv: -kv[1])),
        financial_summary=summary,
        exceptions=exceptions,
    )


def render_status_note_markdown(note: StatusNote) -> str:
    """Format a structured StatusNote into a clean, readable Markdown document."""
    banner = (
        "> **STATUS: DRAFT — PENDING HUMAN APPROVAL** (Do not distribute until reviewed)"
        if note.approval_status != "APPROVED"
        else "> **STATUS: APPROVED FOR DISTRIBUTION**"
    )
    sheet_line = f" | **Sheet:** `{note.sheet_name}`" if note.sheet_name else ""
    metrics_md = "\n".join(f"- {m}" for m in note.key_metrics)
    exceptions_md = (
        "\n".join(f"- {e}" for e in note.top_exceptions)
        if note.top_exceptions
        else "- None — all rows passed validation."
    )
    steps_md = "\n".join(f"{i}. {s}" for i, s in enumerate(note.recommended_next_steps, start=1))

    return (
        f"# {note.title}\n\n"
        f"{banner}\n\n"
        f"**Date:** {note.date} | **Source:** `{Path(note.source_file).name}`{sheet_line} | "
        f"**Overall Status:** `{note.overall_status}`\n\n"
        f"## Executive Summary\n{note.executive_summary}\n\n"
        f"## Key Metrics\n{metrics_md}\n\n"
        f"## Priority Exceptions\n{exceptions_md}\n\n"
        f"## Recommended Next Steps\n{steps_md}\n"
    )


def write_status_note(
    note: StatusNote,
    output_path: Optional[str] = None,
    approved: bool = False,
    dry_run: bool = False,
) -> Tuple[str, Optional[str]]:
    """
    Tool 4: Render and optionally persist the status note with a Human-in-the-Loop approval gate.
    If dry_run=True, returns (markdown_preview, None) without touching disk.
    """
    note_to_write = note.model_copy(
        update={"approval_status": "APPROVED" if approved else "DRAFT_PENDING_APPROVAL"}
    )
    md = render_status_note_markdown(note_to_write)

    if dry_run or not output_path:
        return md, None

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    return md, str(out)


def export_audit_workbook_bytes(
    report: ExceptionReport,
    review_states: Optional[Dict[Tuple[int, str], str]] = None,
) -> bytes:
    """
    Tool 5: Export a formatted 2-sheet Excel (.xlsx) Audit Workbook (Summary + Flagged_Exceptions).
    Returns raw .xlsx bytes ready for Streamlit download or disk export.
    """
    wb = openpyxl.Workbook()
    header_fill = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    sev_fills = {
        "high": PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"),
        "medium": PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),
        "low": PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid"),
    }

    # Sheet 1: Summary
    ws_sum = wb.active
    ws_sum.title = "Summary"
    ws_sum.append(["Metric", "Value"])
    for cell in ws_sum[1]:
        cell.fill = header_fill
        cell.font = header_font

    fin = report.financial_summary
    summary_rows = [
        ("Source File", Path(report.file_path).name),
        ("Worksheet", report.sheet_name or "CSV"),
        ("Total Rows Scanned", report.total_rows),
        ("Clean Rows", report.clean_rows),
        ("Rows With Exceptions", report.rows_with_exceptions),
        ("Total Exceptions", report.total_exceptions),
        ("High Severity", report.by_severity.get("high", 0)),
        ("Medium Severity", report.by_severity.get("medium", 0)),
        ("Low Severity", report.by_severity.get("low", 0)),
        ("Total Validated Amount (INR)", fin.total_valid_amount_inr),
        ("Approved Amount (INR)", fin.approved_amount_inr),
        ("Pending Amount (INR)", fin.pending_amount_inr),
        ("Rejected Amount (INR)", fin.rejected_amount_inr),
    ]
    for k, v in summary_rows:
        ws_sum.append([k, v])
    ws_sum.column_dimensions["A"].width = 30
    ws_sum.column_dimensions["B"].width = 28

    # Sheet 2: Flagged_Exceptions
    ws_exc = wb.create_sheet("Flagged_Exceptions")
    headers = [
        "Row",
        "Record ID",
        "Column",
        "Rule Violated",
        "Severity",
        "Observed Value",
        "Suggested Action",
        "Review State",
    ]
    ws_exc.append(headers)
    for cell in ws_exc[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left")

    for exc in report.exceptions:
        state = (
            review_states.get((exc.row_number, exc.rule_violated), exc.review_state)
            if review_states
            else exc.review_state
        )
        ws_exc.append(
            [
                exc.row_number,
                exc.record_id,
                exc.column,
                exc.rule_violated,
                exc.severity.upper(),
                exc.observed_value,
                exc.suggested_action,
                state,
            ]
        )
        sev_cell = ws_exc.cell(row=ws_exc.max_row, column=5)
        if exc.severity in sev_fills:
            sev_cell.fill = sev_fills[exc.severity]

    widths = [8, 16, 16, 26, 12, 24, 48, 18]
    for i, w in enumerate(widths, start=1):
        ws_exc.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
