"""Central configuration for techtisan.

Loads all secrets and endpoints from the environment (optionally via a local
``.env`` file). Nothing sensitive is hardcoded — see ``.env.example`` for the
expected variables.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Load a local .env if present (repo root or src/). Never committed.
_SRC_DIR = Path(__file__).resolve().parent.parent          # .../src
_REPO_ROOT = _SRC_DIR.parent                               # repo root
for _candidate in (_REPO_ROOT / ".env", _SRC_DIR / ".env"):
    if _candidate.exists():
        load_dotenv(_candidate)
        break


class Config:
    """Resolved runtime configuration, read once at import time."""

    # --- LLM / embedding endpoint ---
    OPENAI_BASE_URL: str = os.environ.get(
        "OPENAI_BASE_URL", "https://api.openai.com/v1"
    )
    # Accept either name; MLASS_API_KEY is what the proxy uses.
    API_KEY: str = os.environ.get("MLASS_API_KEY") or os.environ.get(
        "OPENAI_API_KEY", ""
    )

    # --- Model names ---
    LLM_MODEL: str = os.environ.get("TECHTISAN_LLM_MODEL", "gpt-4o-mini")
    EMBED_MODEL: str = os.environ.get(
        "TECHTISAN_EMBED_MODEL", "text-embedding-3-small"
    )

    # --- Paths ---
    DOC_DIR: str = os.environ.get("TECHTISAN_DOC_DIR", str(_SRC_DIR / "doc"))
    PERSIST_DIR: str = os.environ.get(
        "TECHTISAN_PERSIST_DIR", str(_SRC_DIR / "storage")
    )

    # --- Retrieval ---
    SIMILARITY_TOP_K: int = int(os.environ.get("TECHTISAN_TOP_K", "3"))

    # --- Conversation memory (used when a client sends prior turns to /ask) ---
    CHAT_MODE: str = os.environ.get(
        "TECHTISAN_CHAT_MODE", "condense_plus_context"
    )
    MEMORY_TOKEN_LIMIT: int = int(
        os.environ.get("TECHTISAN_MEMORY_TOKEN_LIMIT", "3000")
    )

    # --- API service URL (used by thin clients: web/maya/unreal) ---
    API_URL: str = os.environ.get("TECHTISAN_API_URL", "http://localhost:8000")

    @classmethod
    def require_api_key(cls) -> str:
        """Return the API key or raise a clear error if it's missing."""
        if not cls.API_KEY:
            raise RuntimeError(
                "No API key found. Set MLASS_API_KEY (or OPENAI_API_KEY) in your "
                "environment or a .env file. See .env.example."
            )
        return cls.API_KEY


config = Config()