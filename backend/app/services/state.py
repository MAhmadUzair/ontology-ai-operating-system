from __future__ import annotations

import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import networkx as nx

from app.graph.ontology import create_graph


@dataclass
class Artifact:
    id: str
    prompt: str
    content: str
    constraints: dict[str, Any]
    rag_context: list[dict[str, Any]]
    compliance: dict[str, Any]
    created_at: str
    stale: bool = False
    stale_reason: str | None = None


@dataclass
class AppState:
    lock: threading.Lock = field(default_factory=threading.Lock)
    graph: nx.MultiDiGraph = field(default_factory=create_graph)
    artifacts: dict[str, Artifact] = field(default_factory=dict)
    last_artifact_id: str | None = None


app_state = AppState()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
 
