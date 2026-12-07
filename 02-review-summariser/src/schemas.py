"""Strict Pydantic schemas for Agent 2: Review Summariser (HITL)."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


Sentiment = Literal["positive", "negative", "mixed", "neutral"]
Urgency = Literal["high", "medium", "low"]
ReviewApprovalStatus = Literal["PENDING_APPROVAL", "APPROVED", "EDITED_AND_APPROVED", "REJECTED"]


class TaggedReview(BaseModel):
    review_id: str
    rating: int = Field(..., ge=1, le=5)
    scrubbed_text: str
    sentiment: Sentiment
    themes: List[str] = Field(default_factory=list)
    urgency: Urgency = "low"
    risk_flag: Optional[str] = None
    injection_detected: bool = False


class ThemeCluster(BaseModel):
    theme_name: str
    review_count: int
    avg_rating: float
    sentiment_breakdown: Dict[str, int] = Field(default_factory=dict)
    representative_quotes: List[str] = Field(default_factory=list)
    original_draft: str
    current_draft: str
    policy_warnings: List[str] = Field(default_factory=list)
    contains_risk_escalation: bool = False
    approval_status: ReviewApprovalStatus = "PENDING_APPROVAL"


class LLMThemeReply(BaseModel):
    theme_name: str
    polite_response: str


class ReviewAnalysisResult(BaseModel):
    success: bool = True
    error_message: Optional[str] = None
    source_file: str = ""
    total_reviews: int = 0
    avg_rating: float = 0.0
    batch_count: int = 0
    pii_redactions: int = 0
    risk_flagged_count: int = 0
    injection_blocked_count: int = 0
    themes: List[ThemeCluster] = Field(default_factory=list)
    tagged_reviews: List[TaggedReview] = Field(default_factory=list)
    trace: Dict[str, Any] = Field(default_factory=dict)
