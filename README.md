## Ontology-Driven AI Operating System (MVP)

Production-quality MVP showcasing **ontology-controlled AI behavior** for branding/marketing use cases.

### What you get
- **Knowledge graph / ontology layer** (NetworkX): Brand → Tone → VoiceRules; Brand → Audience; Brand → ContentType
- **RAG retrieval layer**: document chunking + embeddings + similarity retrieval (stable MVP vector store)
- **Multi-agent execution** (LangGraph): Planner → Ontology → RAG → Writer → Compliance
- **Propagation engine (critical)**: updating ontology marks prior outputs stale, emits propagation events, and **auto-regenerates the latest output** with fresh constraints + re-checks compliance
- **Compliance / validation**: rule-based checks for tone + voice constraints (pluggable for LLM eval)
- **Modern SaaS-grade UI** (Next.js App Router): 3-panel AI OS layout, dark default, Zustand state, React Query, shadcn/ui, Framer Motion, toast notifications

### Repo structure
- `backend/`: FastAPI + graph + RAG + agents + propagation + logs
- `frontend/`: Next.js 14+ App Router UI

### Quickstart
#### Backend
From repo root:

```bash
python -m venv backend\.venv
backend\.venv\Scripts\python -m pip install -U pip
backend\.venv\Scripts\python -m pip install -e backend
backend\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

Optional (better generation quality):
- Set `OPENAI_API_KEY` to enable LLM-based Planner/Writer. Without it, the system runs in deterministic fallback mode while still demonstrating ontology + propagation + RAG + compliance.

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

UI expects backend at `http://127.0.0.1:8000`. To change it, set:
- `NEXT_PUBLIC_API_BASE`

### Demo walkthrough (what to show in marketing)
- **Dashboard**: shows brand profile, current tone, audience, and system status.
- **Content Generator**: enter a request and click Generate.
  - Watch the **Activity panel** stream Planner/Ontology/RAG/Writer/Compliance steps.
  - Compliance panel shows pass/fail + issues/suggestions.
- **Ontology Graph**: switch Tone (Professional ↔ Casual).
  - UI calls `/update-ontology`, which emits propagation events and **auto-regenerates the latest content**.
  - Activity panel shows propagation events + the regenerated run’s agent trace.
- **Logs**: full traceability view for runs and propagation.

### Architecture notes
- **Graph control plane**: `backend/app/graph/ontology.py`
- **Propagation**: `backend/app/services/propagation.py` + `/update-ontology`
- **Agents**: `backend/app/agents/flow.py` (LangGraph)
- **RAG**: `backend/app/rag/store.py` + sample docs in `backend/app/rag/sample_docs.py`
- **Frontend shell**: `frontend/src/components/os/AppFrame.tsx` (3-panel layout)

