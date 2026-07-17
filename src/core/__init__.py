"""Core package: configuration and the document engine.

Exposes a process-wide :class:`DocEngine` singleton via :func:`get_engine` so the
vector index is loaded once and reused across API requests.
"""
from typing import Optional

from .config import config
from .engine import DocEngine

__all__ = ["config", "DocEngine", "get_engine"]

_engine: Optional[DocEngine] = None


def get_engine() -> DocEngine:
    """Return the shared :class:`DocEngine`, building it on first use."""
    global _engine
    if _engine is None:
        _engine = DocEngine()
    return _engine