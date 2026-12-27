from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class BenchmarkTask(BaseModel):
    id: str
    question: str
    expected_doc_ids: list[str] = Field(default_factory=list)
    answerable: bool = True


class RetrievedChunk(BaseModel):
    chunk_id: str
    doc_id: str
    text: str
    score: float


class TraceSpan(BaseModel):
    step: int
    agent: str
    action: str
    latency_ms: float
    tokens_in: int = 0
    tokens_out: int = 0
    status: Literal["ok", "retry", "blocked", "error"] = "ok"
    meta: dict[str, Any] = Field(default_factory=dict)


class AgentAnswer(BaseModel):
    answer: str
    citations: list[str] = Field(default_factory=list)
    abstained: bool = False
    verified: bool = False
    failure_tag: str | None = None


class RunConfig(BaseModel):
    run_name: str
    orchestrator: Literal["single_rag", "supervisor", "state_graph"] = "single_rag"
    top_k: int = 3
    hybrid_alpha: float = 0.5
    rerank: bool = False
    max_hops: int = 3
    max_tokens: int = 8000
    timeout_s: float = 20.0


class TaskResult(BaseModel):
    task_id: str
    question: str
    answerable: bool
    expected_doc_ids: list[str]
    retrieved_doc_ids: list[str]
    answer: AgentAnswer
    spans: list[TraceSpan]
    total_latency_ms: float
    total_tokens: int
    estimated_cost_usd: float


class BenchmarkReport(BaseModel):
    run_name: str
    orchestrator: str
    dataset_hash: str
    index_hash: str
    metrics: dict[str, float]
    failure_counts: dict[str, int]
    results: list[TaskResult]
