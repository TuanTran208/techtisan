"""Core document engine for techtisan.

``DocEngine`` wraps LlamaIndex to provide Retrieval-Augmented Generation over the
pipeline documentation in ``src/doc``. It is the single place that talks to the
LLM / embedding endpoint and the on-disk vector index.

All configuration (endpoint, keys, model names, paths, top-k) comes from
:data:`src.core.config.config` — nothing is hardcoded here. This is a refactor of
the original ``LlamaIndexEngine`` in ``src/agent.py``, with two improvements:

* Citations now carry a **real retrieved-text snippet** instead of a placeholder.
* Adds ``summarize`` and ``checklist`` alongside ``ask``.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from llama_index.core import (
    Settings,
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
    load_index_from_storage,
)
from llama_index.core.llms import ChatMessage, MessageRole
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI as LlamaOpenAI
from llama_index.llms.lmstudio import LMStudio
from llama_index.embeddings.openai_like import OpenAILikeEmbedding


from .config import config

# Length of the evidence snippet kept per cited source node.
_SNIPPET_CHARS = 300


def _make_snippet(text: str, limit: int = _SNIPPET_CHARS) -> str:
    """Collapse whitespace and truncate retrieved text into a short evidence snippet."""
    collapsed = " ".join((text or "").split())
    if len(collapsed) <= limit:
        return collapsed
    return collapsed[:limit].rstrip() + "…"


class DocEngine:
    """LlamaIndex-backed RAG engine over the pipeline docs.

    Build once (it loads or builds the vector index) and reuse — see
    :func:`src.core.get_engine` for the process-wide singleton.
    """

    def __init__(self) -> None:
        print("\n[System] Initializing DocEngine (LlamaIndex)...")

        config.require_api_key()

        # Point LlamaIndex at the configured LLM + embedding endpoint.
        # Settings.llm = LlamaOpenAI(
        #     api_key=config.API_KEY,
        #     api_base=config.OPENAI_BASE_URL,
        #     model=config.LLM_MODEL,
        # )
        # Settings.embed_model = OpenAIEmbedding(
        #     api_key=config.API_KEY,
        #     api_base=config.OPENAI_BASE_URL,
        #     model=config.EMBED_MODEL,
        # )
        Settings.llm = LMStudio(
                api_key=config.API_KEY,
                base_url=config.OPENAI_BASE_URL,
                model_name=config.LLM_MODEL
            )
        Settings.embed_model = OpenAILikeEmbedding(
            api_base=config.OPENAI_BASE_URL,
            api_key=config.API_KEY,
            model_name=config.EMBED_MODEL,
            dimensions = 768
        )

        self.doc_dir = config.DOC_DIR
        self.persist_dir = config.PERSIST_DIR

        self.index = self._load_or_build_index()
        self.query_engine = self.index.as_query_engine(
            similarity_top_k=config.SIMILARITY_TOP_K
        )
        print("[System] DocEngine ready.")

    # --- index lifecycle ---------------------------------------------------

    def _load_or_build_index(self) -> VectorStoreIndex:
        """Load the persisted index, or build it from ``doc_dir`` on first run."""
        if not os.path.exists(self.persist_dir) or not os.listdir(self.persist_dir):
            print(
                f"[System] Building new index from {self.doc_dir}. "
                "This may take a moment..."
            )
            documents = SimpleDirectoryReader(self.doc_dir, recursive=True).load_data()
            index = VectorStoreIndex.from_documents(documents)
            index.storage_context.persist(persist_dir=self.persist_dir)
            print(f"[System] Index built and saved to {self.persist_dir}")
            return index

        print("[System] Loading existing vector index from disk...")
        storage_context = StorageContext.from_defaults(persist_dir=self.persist_dir)
        return load_index_from_storage(storage_context)

    # --- helpers -----------------------------------------------------------

    @staticmethod
    def _citations_from_response(response: Any) -> List[Dict[str, str]]:
        """Extract real citations (source file + evidence snippet) from a response."""
        citations: List[Dict[str, str]] = []
        for node in getattr(response, "source_nodes", []):
            print("TroubleShoot", node)
            file_name = node.metadata.get("file_name", "Unknown File")
            snippet = _make_snippet(node.get_content())
            # One badge per file; keep the first (highest-scoring) snippet.
            if not any(c["source_file"] == file_name for c in citations):
                citations.append({"source_file": file_name, "snippet": snippet})
        return citations

    @staticmethod
    def _build_memory(history: List[Any]) -> ChatMemoryBuffer:
        """Seed a fresh memory buffer from client-supplied prior conversation turns.

        ``history`` items may be Pydantic ``ChatTurn`` models or plain dicts with
        ``role``/``content`` keys. Anything other than an ``assistant`` turn is
        treated as a user turn.
        """
        memory = ChatMemoryBuffer.from_defaults(
            token_limit=config.MEMORY_TOKEN_LIMIT
        )
        messages: List[ChatMessage] = []
        for turn in history:
            role = getattr(turn, "role", None)
            content = getattr(turn, "content", None)
            if role is None and isinstance(turn, dict):
                role = turn.get("role")
                content = turn.get("content")
            msg_role = (
                MessageRole.ASSISTANT
                if str(role).lower() == "assistant"
                else MessageRole.USER
            )
            messages.append(ChatMessage(role=msg_role, content=content or ""))
        if messages:
            memory.set(messages)
        return memory

    # --- public API --------------------------------------------------------

    def ask(self, query: str, history: Optional[List[Any]] = None) -> Dict[str, Any]:
        """Answer a question from the docs, returning the answer plus real citations.

        With no ``history`` this is a stateless one-shot query (the behavior the
        Maya/Unreal clients rely on). When ``history`` is supplied, a chat engine is
        built per request — seeded with those prior turns — so the answer is aware of
        the conversation. The engine itself keeps no per-user state.
        """
        print(f"\n[DocEngine] ask: {query!r} (history turns: {len(history or [])})")
        if not history:
            response = self.query_engine.query(query)
            print(response)
        else:
            chat_engine = self.index.as_chat_engine(
                chat_mode=config.CHAT_MODE,
                memory=self._build_memory(history),
                similarity_top_k=config.SIMILARITY_TOP_K,
            )
            response = chat_engine.chat(query)
        return {
            "answer": str(response),
            "citations": self._citations_from_response(response),
        }

    def summarize(self, doc: str = "all") -> Dict[str, Any]:
        """Summarize a single document (by file name) or all docs when ``doc='all'``."""
        print(f"\n[DocEngine] summarize: {doc!r}")
        if doc and doc.lower() != "all":
            prompt = (
                f"Summarize the document '{doc}' for a new 3D artist. "
                "Cover its purpose and the most important rules or conventions it defines. "
                "Use 4-8 concise bullet points."
            )
        else:
            prompt = (
                "Summarize the pipeline documentation for a new 3D artist. "
                "List each guide and, for each, its purpose and the most important rules. "
                "Use concise bullet points grouped by document."
            )
        response = self.query_engine.query(prompt)
        return {
            "answer": str(response),
            "citations": self._citations_from_response(response),
        }

    def checklist(self, task: str) -> Dict[str, Any]:
        """Produce a retrieval-backed pre-publish/action checklist with citations."""
        print(f"\n[DocEngine] checklist: {task!r}")
        prompt = (
            f"An artist is about to: {task}. "
            "Using only the pipeline documentation, produce a concrete, ordered checklist "
            "of what they must verify or do before proceeding. Each item should be a short "
            "actionable step. Reference the relevant rules where they apply."
        )
        response = self.query_engine.query(prompt)
        return {
            "answer": str(response),
            "citations": self._citations_from_response(response),
        }