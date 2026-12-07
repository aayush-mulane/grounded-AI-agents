"""Run the 25-case evaluation suite and export eval/results.csv for portfolio evidence."""

from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
TEST_FILE = EVAL_DIR / "test_workflow_agent.py"
RESULTS_CSV = EVAL_DIR / "results.csv"


def main() -> int:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", str(TEST_FILE), "-v", "--tb=short"],
        capture_output=True,
        text=True,
    )
    print(proc.stdout)
    if proc.stderr:
        print(proc.stderr, file=sys.stderr)

    rows = []
    for line in proc.stdout.splitlines():
        if "::test_" in line and (" PASSED" in line or " FAILED" in line):
            parts = line.split("::", 1)[1].strip()
            test_name = parts.split(" ", 1)[0]
            outcome = "PASS" if " PASSED" in line else "FAIL"
            rows.append({"test_case": test_name, "outcome": outcome})

    with RESULTS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["test_case", "outcome"])
        writer.writeheader()
        writer.writerows(rows)

    passed = sum(1 for r in rows if r["outcome"] == "PASS")
    print(f"\nLogged {passed}/{len(rows)} passed cases to {RESULTS_CSV}")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
