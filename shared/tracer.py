"""Lightweight observability tracer for latency, tool calls, tokens, and retries."""

from __future__ import annotations

import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class ToolCallEvent:
    tool_name: str
    args_summary: Dict[str, Any]
    status: str  # "ok" | "error" | "recovered"
    duration_ms: float
    output_summary: str


@dataclass
class RunTrace:
    agent_name: str
    mode: str  # "demo" | "live"
    model: str
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    total_duration_ms: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float = 0.0
    retries: int = 0
    pii_redactions: int = 0
    tool_calls: List[ToolCallEvent] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    _start_perf: float = field(default_factory=time.perf_counter, repr=False)

    def record_tool_call(
        self,
        tool_name: str,
        args_summary: Dict[str, Any],
        status: str,
        duration_ms: float,
        output_summary: str,
    ) -> None:
        self.tool_calls.append(
            ToolCallEvent(
                tool_name=tool_name,
                args_summary=args_summary,
                status=status,
                duration_ms=round(duration_ms, 2),
                output_summary=output_summary,
            )
        )

    def add_usage(self, input_tokens: int, output_tokens: int, is_free_tier: bool = True) -> None:
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        if not is_free_tier:
            # Approximate Flash-Lite paid rate fallback ($0.10 / 1M in, $0.40 / 1M out)
            self.estimated_cost_usd += (input_tokens * 0.10 + output_tokens * 0.40) / 1_000_000

    def finish(self) -> None:
        self.total_duration_ms = round((time.perf_counter() - self._start_perf) * 1000, 2)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data.pop("_start_perf", None)
        return data
