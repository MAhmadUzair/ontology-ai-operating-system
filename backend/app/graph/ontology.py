from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import networkx as nx


@dataclass(frozen=True)
class PropagationEvent:
    node_id: str
    kind: str  # e.g. "tone_changed", "dependent_invalidated"
    message: str
    meta: dict[str, Any]


def create_graph() -> nx.MultiDiGraph:
    """
    Create an in-memory ontology graph representing a brand.

    Node schema:
      - id: str
      - type: str (Brand, Tone, Audience, VoiceRules, ContentType)
      - value: Any

    Edge schema:
      - relation: str (hasTone, targets, enforces, supportsType)
    """
    g = nx.MultiDiGraph()

    # Core nodes
    g.add_node("brand:startup-ai", type="Brand", value={"name": "Startup AI Company"})
    g.add_node("tone:professional", type="Tone", value="Professional")
    g.add_node("audience:startup-founders", type="Audience", value="Startup Founders")
    g.add_node(
        "voice_rules:default",
        type="VoiceRules",
        value=[
            "Short sentences.",
            "No slang.",
            "Clear language.",
        ],
    )
    g.add_node("content_type:marketing_post", type="ContentType", value="Marketing Post")

    # Relationships
    g.add_edge("brand:startup-ai", "tone:professional", relation="hasTone")
    g.add_edge("brand:startup-ai", "audience:startup-founders", relation="targets")
    g.add_edge("tone:professional", "voice_rules:default", relation="enforces")
    g.add_edge("brand:startup-ai", "content_type:marketing_post", relation="supportsType")

    return g


def update_node(g: nx.MultiDiGraph, node_id: str, new_value: Any) -> None:
    if node_id not in g.nodes:
        raise KeyError(f"Unknown node_id: {node_id}")
    g.nodes[node_id]["value"] = new_value


def get_related_constraints(g: nx.MultiDiGraph, node_id: str) -> dict[str, Any]:
    """
    Return constraints that should influence generation given a node.

    For MVP we expose brand + current tone + audience + voice rules.
    """
    if node_id not in g.nodes:
        raise KeyError(f"Unknown node_id: {node_id}")

    # Find the brand root (simple heuristic: first Brand node).
    brand_ids = [n for n, d in g.nodes(data=True) if d.get("type") == "Brand"]
    brand_id = brand_ids[0] if brand_ids else None

    tone_id = None
    audience_id = None
    voice_rules_id = None

    if brand_id:
        for _, tgt, data in g.out_edges(brand_id, data=True):
            rel = data.get("relation")
            if rel == "hasTone":
                tone_id = tgt
            elif rel == "targets":
                audience_id = tgt

    if tone_id:
        for _, tgt, data in g.out_edges(tone_id, data=True):
            if data.get("relation") == "enforces":
                voice_rules_id = tgt

    return {
        "brand": g.nodes[brand_id]["value"] if brand_id else None,
        "tone": g.nodes[tone_id]["value"] if tone_id else None,
        "audience": g.nodes[audience_id]["value"] if audience_id else None,
        "voice_rules": g.nodes[voice_rules_id]["value"] if voice_rules_id else [],
    }


def _downstream_nodes(g: nx.MultiDiGraph, start: str) -> list[str]:
    # MultiDiGraph doesn't have descendants directly; convert to DiGraph for traversal.
    dg = nx.DiGraph()
    for u, v, data in g.edges(data=True):
        dg.add_edge(u, v, relation=data.get("relation"))
    return list(nx.descendants(dg, start))


def propagate_changes(g: nx.MultiDiGraph, node_id: str) -> list[PropagationEvent]:
    """
    CRITICAL FEATURE:
    When a node changes, identify dependents and emit propagation events.

    The propagation engine in services/propagation.py consumes these events and
    invalidates/regenerates artifacts.
    """
    if node_id not in g.nodes:
        raise KeyError(f"Unknown node_id: {node_id}")

    node_type = g.nodes[node_id].get("type")
    events: list[PropagationEvent] = []

    dependents = _downstream_nodes(g, node_id)
    events.append(
        PropagationEvent(
            node_id=node_id,
            kind="node_updated",
            message=f"Ontology node updated: {node_id} ({node_type})",
            meta={"node_type": node_type, "dependents": dependents},
        )
    )

    # Explicit business rule: tone impacts voice rules and all generated content.
    if node_type == "Tone":
        events.append(
            PropagationEvent(
                node_id=node_id,
                kind="tone_changed",
                message="Tone changed -> downstream constraints and outputs must be refreshed.",
                meta={"affected": dependents},
            )
        )

    # Generic dependent invalidations.
    for dep in dependents:
        events.append(
            PropagationEvent(
                node_id=dep,
                kind="dependent_invalidated",
                message=f"Dependent node impacted: {dep}",
                meta={"upstream": node_id},
            )
        )

    return events
 
