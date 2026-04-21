from __future__ import annotations

import hashlib
from dataclasses import dataclass

from app.utils.settings import settings


@dataclass(frozen=True)
class EmbeddingClient:
    """
    Embeddings abstraction with safe fallback.

    - If OPENAI_API_KEY is set, uses OpenAI embeddings.
    - Otherwise, uses a deterministic hashing-based embedding to keep the RAG
      pipeline runnable locally (still demonstrating chunking + retrieval).
    """

    def __post_init__(self) -> None:
        # dataclass frozen; no init work
        return None

    def enabled(self) -> bool:
        return bool(settings.openai_api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if settings.openai_api_key:
            try:
                from openai import OpenAI  # type: ignore

                client = OpenAI(api_key=settings.openai_api_key)
                resp = client.embeddings.create(model=settings.openai_embeddings_model, input=texts)
                return [d.embedding for d in resp.data]
            except Exception:
                # Fall back silently to keep dev UX smooth.
                pass

        return [self._hash_embed(t) for t in texts]

    def _hash_embed(self, text: str, dims: int = 256) -> list[float]:
        h = hashlib.sha256(text.encode("utf-8")).digest()
        # Expand bytes to dims via repeated hashing.
        buf = bytearray()
        seed = h
        while len(buf) < dims:
            seed = hashlib.sha256(seed).digest()
            buf.extend(seed)
        return [((b / 255.0) * 2.0 - 1.0) for b in buf[:dims]]


embedding_client = EmbeddingClient()
 
