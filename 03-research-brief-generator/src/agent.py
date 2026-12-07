"""Agent 3: Research Brief Generator — source-isolated 1-page brief with automated fact-checking."""

from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from shared.llm_client import LLMClient, LLMConfigError
from shared.tracer import RunTrace
from .schemas import LLMBriefDraft, ResearchBriefResult, SourceDocument, VerifiedFact
from .tools import extract_fact_table, load_source_pack, verify_brief_citations

BRIEF_SYSTEM_INSTRUCTION = (
    "You are an institutional market research analyst writing a crisp ONE-PAGE market brief "
    "(~350-450 words). You receive a verified FactTable extracted from trusted sources. "
    "STRICT SOURCE DISCIPLINE: Every single sentence that mentions a number, percentage, "
    "currency amount, or year MUST include an inline Markdown link [Source Title](EXACT_URL) "
    "using ONLY URLs present in the FactTable. Never invent, round, or extrapolate figures."
)


def _deterministic_brief_markdown(
    topic: str,
    sources: List[SourceDocument],
    facts: List[VerifiedFact],
    approved: bool = False,
) -> str:
    """Build a citation-locked 1-page Markdown brief directly from verified facts."""
    banner = (
        "> **STATUS: APPROVED FOR DISTRIBUTION**"
        if approved
        else "> **STATUS: DRAFT — PENDING HUMAN APPROVAL** (Verify every link before sharing)"
    )
    today = datetime.now().strftime("%Y-%m-%d")

    lead_fact = facts[0] if facts else None
    exec_line = (
        f"{lead_fact.verbatim_quote} ([{lead_fact.source_title}]({lead_fact.url}))"
        if lead_fact
        else f"This brief summarizes verified market evidence for {topic} across {len(sources)} cited sources."
    )

    bullets = [
        f"- {f.verbatim_quote} ([{f.source_title}]({f.url}))"
        for f in facts[1:7]
    ]
    if not bullets and lead_fact:
        bullets = [f"- {lead_fact.verbatim_quote} ([{lead_fact.source_title}]({lead_fact.url}))"]

    outlook_fact = facts[-1] if len(facts) > 1 else lead_fact
    outlook = (
        f"Looking ahead, decision-makers should track these baseline benchmarks: "
        f"{outlook_fact.verbatim_quote} ([{outlook_fact.source_title}]({outlook_fact.url}))"
        if outlook_fact
        else "Further primary research is recommended before committing capital."
    )

    refs = "\n".join(
        f"{i}. [{s.title}]({s.url}) — *Published: {s.published_date}*"
        for i, s in enumerate(sources, start=1)
    )

    return (
        f"# Market Brief: {topic}\n\n"
        f"{banner}\n\n"
        f"**Prepared:** {today} | **Sources Audited:** {len(sources)} | **Verified Facts:** {len(facts)}\n\n"
        f"## Executive Snapshot\n{exec_line}\n\n"
        f"## Key Verified Findings\n" + "\n".join(bullets) + "\n\n"
        f"## Strategic Outlook\n{outlook}\n\n"
        f"## Sources Referenced\n{refs}\n"
    )


class ResearchBriefAgent:
    """Generates a 1-page market brief where every figure is linked and verified against its source."""

    def __init__(
        self,
        mode: str = "demo",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        self.mode = mode.lower().strip()
        self.llm = LLMClient(api_key=api_key, model=model)

    def run(self, file_path: str, approved: bool = False) -> ResearchBriefResult:
        trace = RunTrace(
            agent_name="research-brief-generator",
            mode=self.mode,
            model=self.llm.model if self.mode == "live" else "deterministic-demo",
        )

        # Step 1: Load & validate source pack
        t0 = time.perf_counter()
        try:
            topic, sources = load_source_pack(file_path)
        except Exception as exc:
            trace.record_tool_call(
                tool_name="load_source_pack",
                args_summary={"file": Path(file_path).name},
                status="error",
                duration_ms=(time.perf_counter() - t0) * 1000,
                output_summary=str(exc),
            )
            trace.finish()
            return ResearchBriefResult(
                success=False,
                error_message=str(exc),
                source_file=str(file_path),
                trace=trace.to_dict(),
            )

        trace.record_tool_call(
            tool_name="load_source_pack",
            args_summary={"file": Path(file_path).name},
            status="ok",
            duration_ms=(time.perf_counter() - t0) * 1000,
            output_summary=f"Loaded {len(sources)} HTTPS sources for '{topic}'",
        )

        # Step 2: Extract structured FactTable
        t1 = time.perf_counter()
        facts = extract_fact_table(sources)
        trace.record_tool_call(
            tool_name="extract_fact_table",
            args_summary={"sources": len(sources)},
            status="ok",
            duration_ms=(time.perf_counter() - t1) * 1000,
            output_summary=f"Extracted {len(facts)} verbatim numeric facts",
        )

        # Baseline citation-locked deterministic brief
        det_md = _deterministic_brief_markdown(topic, sources, facts, approved=approved)
        candidate_md = det_md

        # Step 3: Draft 1-page brief (Live Gemini or Demo Mode)
        if self.mode == "live":
            t2 = time.perf_counter()
            fact_payload = [f.model_dump() for f in facts[:10]]
            prompt = (
                f"Topic: {topic}\n"
                f"Verified FactTable (use ONLY these figures and exact URLs):\n"
                + json.dumps(fact_payload, indent=2)
            )
            try:
                draft_obj, in_tok, out_tok = self.llm.generate_structured(
                    prompt=prompt,
                    response_schema=LLMBriefDraft,
                    system_instruction=BRIEF_SYSTEM_INSTRUCTION,
                    temperature=0.1,
                )
                trace.add_usage(in_tok, out_tok, is_free_tier=True)
                banner = (
                    "> **STATUS: APPROVED FOR DISTRIBUTION**"
                    if approved
                    else "> **STATUS: DRAFT — PENDING HUMAN APPROVAL** (Verify every link before sharing)"
                )
                refs = "\n".join(
                    f"{i}. [{s.title}]({s.url}) — *Published: {s.published_date}*"
                    for i, s in enumerate(sources, start=1)
                )
                bullets_md = "\n".join(f"- {b}" for b in draft_obj.key_findings_bullets)
                candidate_md = (
                    f"# {draft_obj.title}\n\n"
                    f"{banner}\n\n"
                    f"**Prepared:** {datetime.now().strftime('%Y-%m-%d')} | **Sources Audited:** {len(sources)}\n\n"
                    f"## Executive Snapshot\n{draft_obj.executive_summary}\n\n"
                    f"## Key Verified Findings\n{bullets_md}\n\n"
                    f"## Strategic Outlook\n{draft_obj.outlook_paragraph}\n\n"
                    f"## Sources Referenced\n{refs}\n"
                )
                trace.record_tool_call(
                    tool_name="llm_draft_brief",
                    args_summary={"model": self.llm.model, "facts_provided": len(fact_payload)},
                    status="ok",
                    duration_ms=(time.perf_counter() - t2) * 1000,
                    output_summary=f"Drafted brief via {self.llm.model}",
                )
            except (LLMConfigError, Exception) as exc:
                trace.retries += 1
                trace.warnings.append(f"Live LLM unavailable ({exc}); used citation-locked deterministic brief.")
                trace.record_tool_call(
                    tool_name="llm_draft_brief",
                    args_summary={"model": self.llm.model},
                    status="recovered",
                    duration_ms=(time.perf_counter() - t2) * 1000,
                    output_summary="Recovered via deterministic brief fallback",
                )

        # Step 4: Deterministic Sentence-Level Citation & Figure Fact-Checker
        t3 = time.perf_counter()
        verified_md, audit_rows, stripped_count = verify_brief_citations(candidate_md, sources)
        verified_cnt = sum(1 for a in audit_rows if a.status == "VERIFIED")
        total_checked = len(audit_rows)
        coverage_pct = round((verified_cnt / total_checked) * 100, 1) if total_checked else 100.0

        trace.record_tool_call(
            tool_name="verify_brief_citations",
            args_summary={"claims_checked": total_checked},
            status="ok" if stripped_count == 0 else "recovered",
            duration_ms=(time.perf_counter() - t3) * 1000,
            output_summary=f"Verified {verified_cnt}/{total_checked} numeric claims; stripped {stripped_count}",
        )
        if stripped_count > 0:
            trace.warnings.append(
                f"Fact-checker stripped {stripped_count} unverified or uncited claim(s) before rendering."
            )

        trace.finish()
        return ResearchBriefResult(
            success=True,
            topic=topic,
            source_file=str(file_path),
            sources_count=len(sources),
            facts_extracted=len(facts),
            verified_claims=verified_cnt,
            stripped_claims=stripped_count,
            citation_coverage_pct=coverage_pct,
            approval_status="APPROVED" if approved else "DRAFT_PENDING_APPROVAL",
            brief_markdown=verified_md,
            deterministic_markdown=det_md,
            sources=sources,
            facts=facts,
            audit_rows=audit_rows,
            trace=trace.to_dict(),
        )
