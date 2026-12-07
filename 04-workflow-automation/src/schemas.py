"""Strict Pydantic schemas for Workflow Automation tools and structured outputs."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


Severity = Literal["high", "medium", "low"]
OverallStatus = Literal["ACTION_REQUIRED", "REVIEW_NEEDED", "ALL_CLEAR"]
ApprovalStatus = Literal["DRAFT_PENDING_APPROVAL", "APPROVED"]
ReviewState = Literal["Pending Review", "Approved", "Resolved", "Escalated", "Dismissed"]


class SpreadsheetInspection(BaseModel):
    file_path: str
    file_format: str  # ".xlsx" | ".csv" | "unknown"
    is_valid: bool
    sheet_names: List[str] = Field(default_factory=list)
    active_sheet: Optional[str] = None
    row_count: int = 0
    columns: List[str] = Field(default_factory=list)
    column_mapping: Dict[str, str] = Field(default_factory=dict)
    missing_required_fields: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    error_code: Optional[str] = None
    error_message: Optional[str] = None


class ExceptionItem(BaseModel):
    row_number: int = Field(..., ge=2, description="1-based spreadsheet row number (header is row 1)")
    record_id: str = Field(..., description="Identifier for the row, or 'ROW_<n>' if missing")
    column: str = Field(..., description="Source column name where the exception occurred")
    rule_violated: str = Field(..., description="Deterministic rule identifier")
    severity: Severity
    observed_value: str = Field(..., description="Raw observed value (PII-scrubbed)")
    suggested_action: str = Field(..., description="Concrete remediation step")
    review_state: ReviewState = "Pending Review"


class FinancialSummary(BaseModel):
    total_valid_amount_inr: float = 0.0
    approved_amount_inr: float = 0.0
    pending_amount_inr: float = 0.0
    rejected_amount_inr: float = 0.0
    flagged_high_value_count: int = 0
    department_totals_inr: Dict[str, float] = Field(default_factory=dict)


class ExceptionReport(BaseModel):
    file_path: str
    sheet_name: Optional[str] = None
    total_rows: int
    clean_rows: int
    rows_with_exceptions: int
    total_exceptions: int
    by_severity: Dict[str, int] = Field(default_factory=dict)
    by_rule: Dict[str, int] = Field(default_factory=dict)
    financial_summary: FinancialSummary = Field(default_factory=FinancialSummary)
    exceptions: List[ExceptionItem] = Field(default_factory=list)


class StatusNote(BaseModel):
    title: str
    date: str
    source_file: str
    sheet_name: Optional[str] = None
    overall_status: OverallStatus
    executive_summary: str
    key_metrics: List[str] = Field(default_factory=list)
    top_exceptions: List[str] = Field(default_factory=list)
    recommended_next_steps: List[str] = Field(default_factory=list)
    approval_status: ApprovalStatus = "DRAFT_PENDING_APPROVAL"


class WorkflowRunResult(BaseModel):
    success: bool
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    inspection: Optional[SpreadsheetInspection] = None
    exception_report: Optional[ExceptionReport] = None
    status_note: Optional[StatusNote] = None
    deterministic_markdown: Optional[str] = None
    draft_markdown: Optional[str] = None
    consistency_check_passed: bool = True
    output_path: Optional[str] = None
    trace: Dict[str, Any] = Field(default_factory=dict)
