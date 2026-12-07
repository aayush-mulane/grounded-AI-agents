"""Strict Pydantic schemas for Agent 1: Campus FAQ Agent."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    chunk_id: str
    doc_name: str
    section: str
    page: int = 1
    text: str


class RetrievedChunk(BaseModel):
    chunk_id: str
    doc_name: str
    section: str
    page: int
    hybrid_score: float
    bm25_score: float
    tfidf_score: float
    query_coverage: float
    text: str


class LLMFAQAnswer(BaseModel):
    answer: str
    refused: bool
    cited_doc: str = "None"
    cited_section: str = "None"


class FAQResult(BaseModel):
    success: bool = True
    error_message: Optional[str] = None
    question: str = ""
    answer: str = ""
    refused: bool = False
    refusal_stage: Optional[str] = None  # "STAGE_1_INJECTION" | "STAGE_1_GATE" | "STAGE_2_LLM" | None
    top_score: float = 0.0
    query_coverage: float = 0.0
    citations: List[str] = Field(default_factory=list)
    retrieved_chunks: List[RetrievedChunk] = Field(default_factory=list)
    docs_indexed: int = 0
    chunks_indexed: int = 0
    trace: Dict[str, Any] = Field(default_factory=dict)
