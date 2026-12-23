from typing import Literal, Any
from pydantic import BaseModel, Field


class ExplainRequest(BaseModel):
    transaction_id: str = Field(min_length=1, max_length=128)


class ReasonCode(BaseModel):
    code: str
    description: str


class PolicyCitation(BaseModel):
    document_id: str | None = None
    document: str | None = None
    chunk_id: str | None = None
    relevance_score: float | None = None


class ExplainResponse(BaseModel):
    transaction_id: str
    risk_level: Literal["LOW", "MEDIUM", "HIGH", "UNKNOWN"]
    risk_summary: str
    reason_codes: list[ReasonCode] = []
    recommended_action: Literal["ALLOW", "REVIEW", "BLOCK"]
    graph_evidence: dict[str, Any] = {}
    policy_citations: list[PolicyCitation] = []
