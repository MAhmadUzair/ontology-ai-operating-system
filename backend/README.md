 ## Ontology-Driven AI Operating System (Backend)
 
 ### What this backend demonstrates
 - **Ontology / knowledge graph**: In-memory NetworkX graph with Brand → Tone → VoiceRules, plus Audience and ContentType.
 - **RAG retrieval**: Chroma persistent vector store, chunking, embeddings abstraction (OpenAI if configured; deterministic fallback if not).
 - **Multi-agent execution**: LangGraph pipeline (Planner → Ontology → RAG → Writer → Compliance).
 - **Propagation (critical)**: Ontology updates emit propagation events, mark prior outputs as stale, and stream logs for traceability.
 - **Compliance / validation**: Rule-based checks for tone + voice rules (and pluggable for LLM-based evaluation).
 
 ### Run locally
 From `backend/`:
 
 ```bash
 python -m venv .venv
 . .venv/bin/activate   # Windows: .venv\Scripts\activate
 pip install -U pip
 pip install -e .
 uvicorn app.main:app --reload --port 8000
 ```
 
 Optional:
 - Set `OPENAI_API_KEY` to enable model-based Planner/Writer. Without it, the system runs in deterministic fallback mode (still showing ontology + propagation + RAG).
 
