"""Strict Pydantic schemas for Agent 3: Research Brief Generator."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


ApprovalStatus = Literal["DRAFT_PENDING_APPROVAL", "APPROVED"]


class SourceDocument(BaseModel):
    source_id: str
    title: str
    url: str
    published_date: str
    excerpt: str


class VerifiedFact(BaseModel):
    fact_id: str
    figure: str
    verbatim_quote: str
    source_id: str
    source_title: str
    url: str
    published_date: str


class ClaimAuditRow(BaseModel):
    sentence: str
    figures_found: List[str] = Field(default_factory=list)
    cited_urls: List[str] = Field(default_factory=list)
    url_verified: bool
    figure_in_source: bool
    status: Literal["VERIFIED", "STRIPPED_UNCITED", "STRIPPED_BAD_URL", "STRIPPED_UNVERIFIED_FIGURE"]


class LLMBriefDraft(BaseModel):
    title: str
    executive_summary: str
    key_findings_bullets: List[str]
    outlook_paragraph: str


class ResearchBriefResult(BaseModel):
    success: bool = True
    error_message: Optional[str] = None
    topic: str = ""
    source_file: str = ""
    sources_count: int = 0
    facts_extracted: int = 0
    verified_claims: int = 0
    stripped_claims: int = 0
    citation_coverage_pct: float = 100.0
    approval_status: ApprovalStatus = "DRAFT_PENDING_APPROVAL"
    brief_markdown: str = ""
    deterministic_markdown: str = ""
    sources: List[SourceDocument] = Field(default_factory=list)
    facts: List[VerifiedFact] = Field(default_factory=list)
    audit_rows: List[ClaimAuditRow] = Field(default_factory=list)
    trace: Dict[str, Any] = Field(default_factory=dict)
