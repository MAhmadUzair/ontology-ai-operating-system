from __future__ import annotations

import json
import uuid
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.graph.ontology import get_related_constraints
from app.rag.store import retrieve_context
from app.services.llm import llm_client
from app.services.logs import log_store
from app.services.state import Artifact, app_state, now_iso


class AgentState(TypedDict, total=False):
    prompt: str
    task: dict[str, Any]
    constraints: dict[str, Any]
    rag: list[dict[str, Any]]
    draft: str
    compliance: dict[str, Any]
    content: str


def _planner(state: AgentState) -> AgentState:
    prompt = state["prompt"]
    log_store.add("agent", "Planner: parsing request into structured task.", {})

    system = (
        "You are a planner for a brand content operating system. "
        "Return a strict JSON object with keys: intent, content_type, target_channel, key_points (array), CTA."
    )
    user = f"User request:\n{prompt}\n\nReturn JSON only."
    res = llm_client.chat(system=system, user=user, temperature=0.1).content.strip()

    task: dict[str, Any]
    try:
        task = json.loads(res)
    except Exception:
        # Heuristic fallback if model output isn't JSON or LLM disabled.
        task = {
            "intent": "generate_marketing_copy",
            "content_type": "Marketing Post",
            "target_channel": "Website",
            "key_points": [],
            "CTA": "Book a demo",
        }

    return {"task": task}


def _ontology_agent(state: AgentState) -> AgentState:
    log_store.add("agent", "Ontology: fetching constraints from knowledge graph.", {})
    constraints = get_related_constraints(app_state.graph, "brand:startup-ai")
    return {"constraints": constraints}


def _rag_agent(state: AgentState) -> AgentState:
    prompt = state["prompt"]
    rag = retrieve_context(prompt, k=5)
    return {"rag": rag}


def _writer(state: AgentState) -> AgentState:
    prompt = state["prompt"]
    task = state.get("task", {})
    constraints = state.get("constraints", {})
    rag = state.get("rag", [])

    log_store.add("agent", "Writer: generating draft with constraints + RAG.", {"tone": constraints.get("tone")})

    voice_rules = constraints.get("voice_rules") or []
    rag_snippets = "\n\n".join([f"- {c['text']}" for c in rag[:3]])

    system = (
        "You write brand-safe marketing content. "
        "Hard requirements: follow the tone and voice rules. "
        "Keep it crisp, concrete, and consistent."
    )
    user = (
        f"User prompt:\n{prompt}\n\n"
        f"Structured task:\n{json.dumps(task, ensure_ascii=False)}\n\n"
        f"Brand constraints:\n"
        f"- Brand: {constraints.get('brand')}\n"
        f"- Audience: {constraints.get('audience')}\n"
        f"- Tone: {constraints.get('tone')}\n"
        f"- Voice rules: {voice_rules}\n\n"
        f"Relevant guidelines excerpts:\n{rag_snippets}\n\n"
        "Write the final content."
    )

    draft = llm_client.chat(system=system, user=user, temperature=0.5).content.strip()
    return {"draft": draft}


def _compliance(state: AgentState) -> AgentState:
    constraints = state.get("constraints", {})
    draft = state.get("draft", "")
    voice_rules: list[str] = list(constraints.get("voice_rules") or [])
    tone: str = str(constraints.get("tone") or "")

    log_store.add("agent", "Compliance: validating output against constraints.", {"tone": tone})

    issues: list[dict[str, Any]] = []

    lower = draft.lower()
    if any(slang in lower for slang in ["gonna", "kinda", "lit", "y'all"]):
        issues.append(
            {
                "code": "voice.no_slang",
                "message": "Detected slang that violates voice rules.",
                "suggestion": "Replace slang with professional alternatives.",
            }
        )

    if tone.lower() == "professional":
        if "!!!" in draft or "insane" in lower or "crazy" in lower:
            issues.append(
                {
                    "code": "tone.professional",
                    "message": "Draft contains hype language inconsistent with Professional tone.",
                    "suggestion": "Use concrete claims and measured language.",
                }
            )

    # Ensure short sentences (very rough heuristic).
    if any(len(s.strip().split()) > 22 for s in draft.replace("\n", " ").split(".") if s.strip()):
        issues.append(
            {
                "code": "voice.short_sentences",
                "message": "Some sentences may be too long for the 'short sentences' rule.",
                "suggestion": "Split long sentences into two shorter ones.",
            }
        )

    status = "pass" if not issues else "fail"
    score = 1.0 if not issues else max(0.1, 1.0 - 0.25 * len(issues))
    compliance = {"status": status, "score": score, "issues": issues, "voice_rules": voice_rules, "tone": tone}
    return {"compliance": compliance, "content": draft}


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("planner", _planner)
    g.add_node("ontology", _ontology_agent)
    g.add_node("rag", _rag_agent)
    g.add_node("writer", _writer)
    g.add_node("compliance", _compliance)

    g.set_entry_point("planner")
    g.add_edge("planner", "ontology")
    g.add_edge("ontology", "rag")
    g.add_edge("rag", "writer")
    g.add_edge("writer", "compliance")
    g.add_edge("compliance", END)

    return g.compile()


_compiled = None


def run_generation(prompt: str) -> Artifact:
    global _compiled
    if _compiled is None:
        _compiled = build_graph()

    run_id = str(uuid.uuid4())
    log_store.add("system", "Generation started.", {"run_id": run_id})

    state: AgentState = {"prompt": prompt}
    final: AgentState = _compiled.invoke(state)  # type: ignore[attr-defined]

    artifact = Artifact(
        id=run_id,
        prompt=prompt,
        content=final.get("content", ""),
        constraints=final.get("constraints", {}),
        rag_context=final.get("rag", []),
        compliance=final.get("compliance", {"status": "pass", "score": 1.0, "issues": []}),
        created_at=now_iso(),
        stale=False,
        stale_reason=None,
    )

    with app_state.lock:
        app_state.artifacts[artifact.id] = artifact
        app_state.last_artifact_id = artifact.id

    log_store.add(
        "system", "Generation completed.", {"run_id": run_id, "status": artifact.compliance.get("status")}
    )
    return artifact
 
