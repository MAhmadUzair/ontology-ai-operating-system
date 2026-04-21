from __future__ import annotations

import threading
import uuid
from collections import deque
from datetime import datetime, timezone
from typing import Any, Deque, Iterable, Literal

from app.utils.settings import settings

LogType = Literal["agent", "ontology", "propagation", "rag", "system", "compliance"]


class LogStore:
    def __init__(self, maxlen: int) -> None:
        self._lock = threading.Lock()
        self._events: Deque[dict[str, Any]] = deque(maxlen=maxlen)

    def add(self, type: LogType, message: str, meta: dict[str, Any] | None = None) -> dict[str, Any]:
        evt = {
            "id": str(uuid.uuid4()),
            "ts": datetime.now(timezone.utc).isoformat(),
            "type": type,
            "message": message,
            "meta": meta or {},
        }
        with self._lock:
            self._events.append(evt)
        return evt

    def list(self, limit: int = 200) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._events)[-limit:]

    def extend(self, events: Iterable[dict[str, Any]]) -> None:
        with self._lock:
            for e in events:
                self._events.append(e)


log_store = LogStore(maxlen=settings.max_logs)
 
