"""Workflow Automation Agent: orchestrates spreadsheet tools, structured output, and post-LLM verification."""

from __future__ import annotations

import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Set, Tuple

from shared.llm_client import LLMClient, LLMConfigError
from shared.pii_scrubber import scrub_pii
from shared.tracer import RunTrace
from .schemas import ExceptionReport, StatusNote, WorkflowRunResult
from .tools import (
    ALL_RULES,
    flag_exceptions,
    inspect_spreadsheet,
    render_status_note_markdown,
    write_status_note,
)


SYSTEM_INSTRUCTION = (
    "You are an operations workflow analyst. You receive a deterministic exception report "
    "already computed from a spreadsheet by Python tools. Never invent numbers, row numbers, "
    "or exceptions not present in the report. Write a concise, executive-ready StatusNote "
    "JSON matching the exact schema. Always set approval_status to 'DRAFT_PENDING_APPROVAL'."
)


def verify_status_note_consistency(note: StatusNote, report: ExceptionReport) -> Tuple[bool, List[str]]:
    """
    Post-LLM consistency guardrail:
    1. Every 'Row <N>' cited in the StatusNote must exist in the Pandas-flagged row set.
    2. Overall status must align with deterministic high-severity exception counts.
    Returns (is_consistent, list_of_violations).
    """
    violations: List[str] = []
    flagged_rows = {exc.row_number for exc in report.exceptions}

    combined_text = " ".join(
        [note.executive_summary] + note.key_metrics + note.top_exceptions + note.recommended_next_steps
    )
    cited_rows = {int(m) for m in re.findall(r"\b[Rr]ow\s+(\d+)\b", combined_text)}
    hallucinated_rows = sorted(cited_rows - flagged_rows)
    if hallucinated_rows:
        violations.append(
            f"Hallucinated row reference(s) not in deterministic exception report: {hallucinated_rows}"
        )

    high_count = report.by_severity.get("high", 0)
    if high_count > 0 and note.overall_status == "ALL_CLEAR":
        violations.append(
            f"Overall status claimed ALL_CLEAR despite {high_count} high-severity exception(s)."
        )
    if report.total_exceptions == 0 and note.overall_status != "ALL_CLEAR":
        violations.append(
            f"Overall status claimed {note.overall_status} despite 0 exceptions."
        )

    return len(violations) == 0, violations


def _deterministic_status_note(report: ExceptionReport, run_date: str) -> StatusNote:
    """Offline/Demo Mode synthesis using exact figures from the deterministic ExceptionReport."""
    high = report.by_severity.get("high", 0)
    med = report.by_severity.get("medium", 0)
    low = report.by_severity.get("low", 0)

    if high > 0:
        overall = "ACTION_REQUIRED"
    elif med > 0 or low > 0:
        overall = "REVIEW_NEEDED"
    else:
        overall = "ALL_CLEAR"

    fin = report.financial_summary
    source_name = Path(report.file_path).name

    if report.total_exceptions == 0:
        exec_summary = (
            f"All {report.total_rows} rows in {source_name} passed validation with zero exceptions. "
            f"Total validated spend is INR {fin.total_valid_amount_inr:,.2f}."
        )
    else:
        exec_summary = (
            f"Scanned {report.total_rows} rows in {source_name}: {report.clean_rows} rows are clean "
            f"and {report.rows_with_exceptions} rows triggered {report.total_exceptions} exception(s) "
            f"({high} high, {med} medium, {low} low). Total validated spend is "
            f"INR {fin.total_valid_amount_inr:,.2f} (Approved: INR {fin.approved_amount_inr:,.2f}, "
            f"Pending: INR {fin.pending_amount_inr:,.2f})."
        )

    key_metrics = [
        f"Rows Scanned: {report.total_rows} ({report.clean_rows} clean, {report.rows_with_exceptions} flagged)",
        f"Exceptions by Severity: High={high}, Medium={med}, Low={low}",
        f"Total Validated Amount: INR {fin.total_valid_amount_inr:,.2f}",
        f"Approved / Pending / Rejected: INR {fin.approved_amount_inr:,.2f} / "
        f"INR {fin.pending_amount_inr:,.2f} / INR {fin.rejected_amount_inr:,.2f}",
    ]
    if fin.flagged_high_value_count > 0:
        key_metrics.append(
            f"High-Value Entries (> INR 50,000): {fin.flagged_high_value_count}"
        )

    sev_order = {"high": 0, "medium": 1, "low": 2}
    ordered = sorted(report.exceptions, key=lambda e: (sev_order[e.severity], e.row_number))
    top_exceptions = [
        f"[{e.severity.upper()}] Row {e.row_number} ({e.record_id}) — {e.rule_violated} "
        f"in `{e.column}` (`{e.observed_value}`): {e.suggested_action}"
        for e in ordered[:8]
    ]
    if len(ordered) > 8:
        top_exceptions.append(
            f"...and {len(ordered) - 8} additional exception(s) logged in the full report."
        )

    next_steps = []
    if high > 0:
        next_steps.append(
            f"Resolve all {high} high-severity data integrity issue(s) before payout."
        )
    if fin.flagged_high_value_count > 0:
        next_steps.append(
            f"Obtain HOD/Principal secondary sign-off for {fin.flagged_high_value_count} high-value entry(ies)."
        )
    if report.by_rule.get("OVERDUE_PENDING", 0) > 0:
        next_steps.append(
            f"Escalate {report.by_rule['OVERDUE_PENDING']} overdue pending item(s) older than 30 days."
        )
    if not next_steps:
        next_steps.append("No remediation required; approve and archive this status note.")
    else:
        next_steps.append("Review and approve this draft status note before sharing with stakeholders.")

    return StatusNote(
        title=f"Spreadsheet Audit & Status Note — {source_name}",
        date=run_date,
        source_file=report.file_path,
        sheet_name=report.sheet_name,
        overall_status=overall,  # type: ignore[arg-type]
        executive_summary=exec_summary,
        key_metrics=key_metrics,
        top_exceptions=top_exceptions,
        recommended_next_steps=next_steps,
        approval_status="DRAFT_PENDING_APPROVAL",
    )


class WorkflowAutomationAgent:
    """Tool-using agent that inspects .xlsx/.csv files, flags exceptions, and drafts status notes."""

    def __init__(
        self,
        mode: str = "demo",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_amount_inr: float = 50000.0,
        overdue_days: int = 30,
        enabled_rules: Optional[Set[str]] = None,
    ) -> None:
        self.mode = mode.lower().strip()
        self.max_amount_inr = max_amount_inr
        self.overdue_days = overdue_days
        self.enabled_rules = ALL_RULES if enabled_rules is None else set(enabled_rules)
        self.llm = LLMClient(api_key=api_key, model=model)

    def run(
        self,
        file_path: str,
        sheet_name: Optional[str] = None,
        output_path: Optional[str] = None,
        dry_run: bool = True,
        approved: bool = False,
        reference_date: Optional[datetime] = None,
    ) -> WorkflowRunResult:
        run_date = (reference_date or datetime.now()).strftime("%Y-%m-%d")
        trace = RunTrace(
            agent_name="workflow-automation",
            mode=self.mode,
            model=self.llm.model if self.mode == "live" else "deterministic-demo",
        )

        # Step 1: Tool — inspect_spreadsheet (.xlsx / .csv + schema recovery)
        t0 = time.perf_counter()
        inspection = inspect_spreadsheet(file_path, sheet_name=sheet_name)
        dt = (time.perf_counter() - t0) * 1000
        status = "ok" if inspection.is_valid else "error"
        if inspection.is_valid and inspection.warnings:
            status = "recovered"
            trace.warnings.extend(inspection.warnings)

        trace.record_tool_call(
            tool_name="inspect_spreadsheet",
            args_summary={"file_path": Path(file_path).name, "sheet_name": sheet_name},
            status=status,
            duration_ms=dt,
            output_summary=(
                f"Valid {inspection.file_format} ({inspection.row_count} rows, sheet='{inspection.active_sheet}')"
                if inspection.is_valid
                else f"{inspection.error_code}: {inspection.error_message}"
            ),
        )

        if not inspection.is_valid:
            trace.finish()
            return WorkflowRunResult(
                success=False,
                error_code=inspection.error_code,
                error_message=inspection.error_message,
                inspection=inspection,
                trace=trace.to_dict(),
            )

        # Step 2: Tool — flag_exceptions (deterministic pandas validation)
        t1 = time.perf_counter()
        report = flag_exceptions(
            file_path=file_path,
            sheet_name=inspection.active_sheet if inspection.file_format != ".csv" else None,
            column_map=inspection.column_mapping,
            max_amount_inr=self.max_amount_inr,
            overdue_days=self.overdue_days,
            enabled_rules=self.enabled_rules,
            reference_date=reference_date,
        )
        dt1 = (time.perf_counter() - t1) * 1000
        trace.record_tool_call(
            tool_name="flag_exceptions",
            args_summary={
                "sheet": inspection.active_sheet,
                "max_amount_inr": self.max_amount_inr,
                "overdue_days": self.overdue_days,
                "rules_enabled": len(self.enabled_rules),
            },
            status="ok",
            duration_ms=dt1,
            output_summary=(
                f"{report.total_exceptions} exceptions across {report.rows_with_exceptions}/{report.total_rows} rows"
            ),
        )

        # Always generate the deterministic baseline draft (for side-by-side comparison & safe revert)
        deterministic_note = _deterministic_status_note(report, run_date)
        deterministic_md = render_status_note_markdown(deterministic_note)

        # Step 3: Synthesize structured StatusNote + Post-LLM Consistency Guardrail
        status_note: StatusNote = deterministic_note
        consistency_passed = True

        if self.mode == "live":
            compact_payload = {
                "date": run_date,
                "source_file": Path(file_path).name,
                "sheet_name": inspection.active_sheet,
                "total_rows": report.total_rows,
                "clean_rows": report.clean_rows,
                "rows_with_exceptions": report.rows_with_exceptions,
                "total_exceptions": report.total_exceptions,
                "by_severity": report.by_severity,
                "by_rule": report.by_rule,
                "financial_summary": report.financial_summary.model_dump(),
                "sample_top_exceptions": [e.model_dump() for e in report.exceptions[:12]],
            }
            raw_prompt = (
                "Generate a structured StatusNote JSON from this verified exception report:\n"
                + json.dumps(compact_payload, indent=2, allow_nan=False)
            )
            scrubbed = scrub_pii(raw_prompt)
            trace.pii_redactions += scrubbed.total_redactions

            t2 = time.perf_counter()
            try:
                candidate_note, in_tok, out_tok = self.llm.generate_structured(
                    prompt=scrubbed.scrubbed_text,
                    response_schema=StatusNote,
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.0,
                )
                candidate_note.approval_status = "DRAFT_PENDING_APPROVAL"
                trace.add_usage(in_tok, out_tok, is_free_tier=True)

                # Post-LLM consistency guardrail
                ok, violations = verify_status_note_consistency(candidate_note, report)
                if ok:
                    status_note = candidate_note
                    trace.record_tool_call(
                        tool_name="llm_synthesize_status_note",
                        args_summary={"model": self.llm.model, "pii_redacted": scrubbed.total_redactions},
                        status="ok",
                        duration_ms=(time.perf_counter() - t2) * 1000,
                        output_summary=f"Verified StatusNote ({status_note.overall_status})",
                    )
                else:
                    consistency_passed = False
                    trace.warnings.append(
                        f"Post-LLM consistency check failed ({'; '.join(violations)}); reverted to deterministic Python draft."
                    )
                    status_note = deterministic_note
                    trace.record_tool_call(
                        tool_name="verify_status_note_consistency",
                        args_summary={"model": self.llm.model},
                        status="recovered",
                        duration_ms=(time.perf_counter() - t2) * 1000,
                        output_summary="Reverted to deterministic draft due to consistency drift",
                    )
            except (LLMConfigError, Exception) as exc:
                trace.retries += 1
                trace.warnings.append(
                    f"Live LLM failed ({exc}); fell back gracefully to deterministic synthesis."
                )
                status_note = deterministic_note
                trace.record_tool_call(
                    tool_name="llm_synthesize_status_note",
                    args_summary={"model": self.llm.model},
                    status="recovered",
                    duration_ms=(time.perf_counter() - t2) * 1000,
                    output_summary="Recovered via deterministic StatusNote fallback",
                )
        else:
            t2 = time.perf_counter()
            trace.record_tool_call(
                tool_name="synthesize_status_note_demo",
                args_summary={"mode": "demo"},
                status="ok",
                duration_ms=(time.perf_counter() - t2) * 1000,
                output_summary=f"Generated StatusNote ({status_note.overall_status})",
            )

        # Step 4: Tool — write_status_note (dry-run preview or HITL-gated save)
        t3 = time.perf_counter()
        draft_md, saved_path = write_status_note(
            note=status_note,
            output_path=output_path,
            approved=approved,
            dry_run=dry_run,
        )
        trace.record_tool_call(
            tool_name="write_status_note",
            args_summary={"dry_run": dry_run, "approved": approved},
            status="ok",
            duration_ms=(time.perf_counter() - t3) * 1000,
            output_summary=(
                "Dry-run preview rendered (not written to disk)"
                if saved_path is None
                else f"Saved status note to {Path(saved_path).name}"
            ),
        )

        trace.finish()
        return WorkflowRunResult(
            success=True,
            inspection=inspection,
            exception_report=report,
            status_note=status_note,
            deterministic_markdown=deterministic_md,
            draft_markdown=draft_md,
            consistency_check_passed=consistency_passed,
            output_path=saved_path,
            trace=trace.to_dict(),
        )
