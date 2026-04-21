from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=20_000)


class ComplianceIssue(BaseModel):
    code: str
    message: str
    suggestion: str | None = None


class ComplianceResult(BaseModel):
    status: Literal["pass", "fail"]
    score: float = Field(ge=0.0, le=1.0, default=1.0)
    issues: list[ComplianceIssue] = Field(default_factory=list)


class GenerateResponse(BaseModel):
    content: str
    compliance: ComplianceResult
    logs: list[dict[str, Any]]


class UpdateOntologyRequest(BaseModel):
    node_id: str
    value: str


class GraphNode(BaseModel):
    id: str
    type: str
    value: Any


class GraphEdge(BaseModel):
    source: str
    target: str
    relation: str


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class LogEvent(BaseModel):
    id: str
    ts: datetime
    type: Literal["agent", "ontology", "propagation", "rag", "system", "compliance"]
    message: str
    meta: dict[str, Any] = Field(default_factory=dict)
 
