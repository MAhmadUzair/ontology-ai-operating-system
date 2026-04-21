from __future__ import annotations

from typing import Any

from app.graph.ontology import PropagationEvent, propagate_changes, update_node
from app.services.logs import log_store
from app.services.state import app_state


def _mark_artifacts_stale(reason: str, *, meta: dict[str, Any]) -> int:
    n = 0
    for a in app_state.artifacts.values():
        if not a.stale:
            a.stale = True
            a.stale_reason = reason
            n += 1
    log_store.add("propagation", "Marked artifacts stale.", {"count": n, "reason": reason, **meta})
    return n


def apply_ontology_update(node_id: str, value: Any) -> list[dict[str, Any]]:
    """
    Update ontology node value and run propagation logic.

    Returns emitted propagation events as dicts (also logged).
    """
    with app_state.lock:
        update_node(app_state.graph, node_id, value)
        events: list[PropagationEvent] = propagate_changes(app_state.graph, node_id)

        for e in events:
            log_store.add("propagation", e.message, {"kind": e.kind, **e.meta})

        reason = f"Ontology update: {node_id}"
        _mark_artifacts_stale(reason, meta={"node_id": node_id})

    return [{"node_id": e.node_id, "kind": e.kind, "message": e.message, "meta": e.meta} for e in events]
 
