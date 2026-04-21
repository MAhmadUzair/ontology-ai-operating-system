from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from app.utils.settings import settings


@dataclass(frozen=True)
class LlmResult:
    content: str
    raw: dict[str, Any] | None = None


class LlmClient:
    """
    Minimal abstraction over OpenAI with a deterministic fallback.

    - If OPENAI_API_KEY is configured, uses OpenAI Chat Completions.
    - Otherwise, uses a rules-based fallback so the system still demonstrates
      ontology-driven behavior + propagation in local/dev environments.
    """

    def __init__(self) -> None:
        self._openai = None
        if settings.openai_api_key:
            try:
                from openai import OpenAI  # type: ignore

                self._openai = OpenAI(api_key=settings.openai_api_key)
            except Exception:
                self._openai = None

    def enabled(self) -> bool:
        return self._openai is not None

    def chat(self, *, system: str, user: str, temperature: float = 0.4) -> LlmResult:
        if self._openai is None:
            return LlmResult(content=self._fallback(system=system, user=user))

        resp = self._openai.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
        )
        msg = resp.choices[0].message.content or ""
        return LlmResult(content=msg, raw=json.loads(resp.model_dump_json()))

    def _fallback(self, *, system: str, user: str) -> str:
        # Deterministic, constraint-aware fallback that still proves the architecture.
        # We avoid "toy chatbot" vibes by enforcing tone/rules in the final output shape.
        base = user.strip()
        if len(base) > 600:
            base = base[:600].rstrip() + "…"
        return (
            "Draft (fallback mode — set OPENAI_API_KEY for LLM output).\n\n"
            f"{base}\n\n"
            "Notes: This output is generated without a hosted model. The system still applies ontology "
            "constraints, propagation, and compliance checks to demonstrate controllable behavior."
        )


llm_client = LlmClient()
 
