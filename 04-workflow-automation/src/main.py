"""CLI entry point for Agent 4: Workflow Automation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow running directly as a script from repo root or project folder
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import importlib.util
from pathlib import Path as _Path

# Support importing from dashed folder name "04-workflow-automation"
AGENT_ROOT = _Path(__file__).resolve().parents[1]
if str(AGENT_ROOT) not in sys.path:
    sys.path.insert(0, str(AGENT_ROOT))

from src.agent import WorkflowAutomationAgent  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Workflow Automation Agent on a .xlsx or .csv spreadsheet."
    )
    parser.add_argument("--file", required=True, help="Path to .xlsx or .csv spreadsheet")
    parser.add_argument("--sheet", default=None, help="Optional worksheet name for .xlsx files")
    parser.add_argument("--mode", choices=["demo", "live"], default="demo", help="demo (offline) or live (Gemini API)")
    parser.add_argument("--output", default=None, help="Output Markdown path for status note")
    parser.add_argument("--dry-run", action="store_true", help="Preview status note without saving to disk")
    parser.add_argument("--approve", action="store_true", help="Mark status note as human-approved")
    args = parser.parse_args()

    agent = WorkflowAutomationAgent(mode=args.mode)
    result = agent.run(
        file_path=args.file,
        sheet_name=args.sheet,
        output_path=args.output,
        dry_run=args.dry_run or (args.output is None),
        approved=args.approve,
    )

    if not result.success:
        print(f"[ERROR] {result.error_code}: {result.error_message}", file=sys.stderr)
        return 1

    print(result.draft_markdown)
    if result.output_path:
        print(f"\nSaved to: {result.output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
