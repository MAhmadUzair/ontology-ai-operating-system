from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from app.services.embeddings import embedding_client
from app.services.logs import log_store


def chunk_text(text: str, *, chunk_size: int = 600, overlap: int = 80) -> list[str]:
    text = " ".join(text.split())
    if not text:
        return []
    chunks: list[str] = []
    i = 0
    while i < len(text):
        end = min(len(text), i + chunk_size)
        chunk = text[i:end]
        chunks.append(chunk)
        if end == len(text):
            break
        i = max(0, end - overlap)
    return chunks


@dataclass
class _VectorItem:
    id: str
    text: str
    meta: dict[str, Any]
    embedding: np.ndarray


@dataclass
class SimpleVectorStore:
    """
    Stable, dependency-light vector store for MVP.

    Stores vectors in-memory and retrieves by cosine similarity.
    (This keeps the project runnable on Windows without native crashes.)
    """

    items: list[_VectorItem] = field(default_factory=list)

    def upsert(self, *, ids: list[str], texts: list[str], metadatas: list[dict[str, Any]]) -> None:
        embeddings = embedding_client.embed(texts)
        # Replace existing by id.
        by_id = {it.id: it for it in self.items}
        for i in range(len(ids)):
            emb = np.asarray(embeddings[i], dtype=np.float32)
            by_id[ids[i]] = _VectorItem(id=ids[i], text=texts[i], meta=metadatas[i], embedding=emb)
        self.items = list(by_id.values())

    def query(self, *, query: str, k: int) -> list[dict[str, Any]]:
        if not self.items:
            return []
        q = np.asarray(embedding_client.embed([query])[0], dtype=np.float32)

        # Cosine similarity
        qn = q / (np.linalg.norm(q) + 1e-8)
        sims: list[tuple[float, _VectorItem]] = []
        for it in self.items:
            vn = it.embedding / (np.linalg.norm(it.embedding) + 1e-8)
            sims.append((float(np.dot(qn, vn)), it))
        sims.sort(key=lambda t: t[0], reverse=True)

        out: list[dict[str, Any]] = []
        for score, it in sims[:k]:
            out.append({"id": it.id, "text": it.text, "meta": it.meta, "score": score})
        return out


_store = SimpleVectorStore()


def ingest_documents(docs: list[dict[str, str]]) -> dict[str, Any]:
    ids: list[str] = []
    metadatas: list[dict[str, Any]] = []
    texts: list[str] = []

    for d in docs:
        base_id = d["id"]
        title = d.get("title", "")
        for idx, chunk in enumerate(chunk_text(d["text"])):
            ids.append(f"{base_id}::chunk::{idx}")
            metadatas.append({"doc_id": base_id, "title": title, "chunk": idx})
            texts.append(chunk)

    _store.upsert(ids=ids, texts=texts, metadatas=metadatas)

    log_store.add(
        "rag",
        "Ingested brand guideline documents into vector store.",
        {"docs": len(docs), "chunks": len(texts), "embeddings_mode": "openai" if embedding_client.enabled() else "hash"},
    )

    return {"docs": len(docs), "chunks": len(texts)}


def retrieve_context(query: str, *, k: int = 5) -> list[dict[str, Any]]:
    out = _store.query(query=query, k=k)

    log_store.add("rag", "Retrieved context from vector store.", {"k": k, "results": len(out)})
    return out
 
