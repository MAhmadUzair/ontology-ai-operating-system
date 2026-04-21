from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.agents.flow import run_generation
from app.graph.ontology import get_related_constraints
from app.models.schemas import GenerateRequest, GenerateResponse, GraphResponse, UpdateOntologyRequest
from app.rag.sample_docs import SAMPLE_DOCS
from app.rag.store import ingest_documents
from app.services.logs import log_store
from app.services.propagation import apply_ontology_update
from app.services.state import app_state

router = APIRouter()


@router.on_event("startup")
def _startup() -> None:
    # Idempotent-ish ingest: we just upsert chunk IDs.
    ingest_documents(SAMPLE_DOCS)
    log_store.add("system", "Backend startup complete.", {})


@router.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest) -> GenerateResponse:
    artifact = run_generation(req.prompt)
    logs = log_store.list(limit=250)
    return GenerateResponse(content=artifact.content, compliance=artifact.compliance, logs=logs)


@router.post("/update-ontology")
def update_ontology(req: UpdateOntologyRequest):
    try:
        events = apply_ontology_update(req.node_id, req.value)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))

    regenerated = None
    with app_state.lock:
        last_id = app_state.last_artifact_id
        last_prompt = app_state.artifacts[last_id].prompt if last_id and last_id in app_state.artifacts else None

    if last_prompt:
        log_store.add("propagation", "Auto-regenerating latest output after ontology update.", {"node_id": req.node_id})
        new_artifact = run_generation(last_prompt)
        regenerated = {
            "id": new_artifact.id,
            "content": new_artifact.content,
            "compliance": new_artifact.compliance,
        }

    return {"ok": True, "events": events, "regenerated": regenerated, "logs": log_store.list(limit=250)}


@router.get("/graph", response_model=GraphResponse)
def graph() -> GraphResponse:
    with app_state.lock:
        nodes = [
            {"id": n, "type": d.get("type", "Unknown"), "value": d.get("value")}
            for n, d in app_state.graph.nodes(data=True)
        ]
        edges = [
            {"source": u, "target": v, "relation": d.get("relation", "")}
            for u, v, d in app_state.graph.edges(data=True)
        ]

    return GraphResponse(nodes=nodes, edges=edges)


@router.get("/constraints")
def constraints():
    # Helpful for UI dashboards.
    c = get_related_constraints(app_state.graph, "brand:startup-ai")
    return {"constraints": c}


@router.get("/logs")
def logs(limit: int = 250):
    return {"logs": log_store.list(limit=limit)}
 
