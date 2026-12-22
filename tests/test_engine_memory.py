"""Unit tests for DocEngine's memory handling and one-shot vs chat branching.

These avoid real LLM/index calls: ``_build_memory`` is a pure staticmethod, and
``ask`` is exercised on a lightweight stand-in whose ``query_engine`` /
``as_chat_engine`` are fakes. This keeps the tests fast and offline.
"""
from types import SimpleNamespace

from llama_index.core.llms import MessageRole

from src.api.schemas import ChatTurn
from src.core.engine import DocEngine


# --- _build_memory -------------------------------------------------------


def test_build_memory_maps_roles_from_dicts():
    turns = [
        {"role": "user", "content": "what are the naming rules"},
        {"role": "assistant", "content": "PascalCase"},
    ]
    msgs = DocEngine._build_memory(turns).get_all()
    assert [m.role for m in msgs] == [MessageRole.USER, MessageRole.ASSISTANT]
    assert msgs[0].content == "what are the naming rules"


def test_build_memory_accepts_chatturn_objects():
    turns = [ChatTurn(role="assistant", content="hi"), ChatTurn(role="user", content="yo")]
    msgs = DocEngine._build_memory(turns).get_all()
    assert msgs[0].role == MessageRole.ASSISTANT
    assert msgs[1].role == MessageRole.USER


def test_build_memory_unknown_role_defaults_to_user():
    msgs = DocEngine._build_memory([{"role": "system", "content": "x"}]).get_all()
    assert msgs[0].role == MessageRole.USER


def test_build_memory_empty_history():
    assert DocEngine._build_memory([]).get_all() == []


# --- ask() branching -----------------------------------------------------


class _FakeResponse:
    def __init__(self, text, nodes=None):
        self._text = text
        self.source_nodes = nodes or []

    def __str__(self):
        return self._text


def _make_engine(chat_recorder):
    """Build a DocEngine-like object without running __init__ (no LLM/index)."""
    eng = DocEngine.__new__(DocEngine)

    # One-shot path: query_engine.query(...)
    eng.query_engine = SimpleNamespace(
        query=lambda q: _FakeResponse("one-shot answer")
    )

    # Chat path: index.as_chat_engine(...).chat(...)
    def as_chat_engine(**kwargs):
        chat_recorder["kwargs"] = kwargs
        return SimpleNamespace(
            chat=lambda q: _FakeResponse("chat answer with context")
        )

    eng.index = SimpleNamespace(as_chat_engine=as_chat_engine)
    return eng


def test_ask_without_history_uses_query_engine():
    rec = {}
    eng = _make_engine(rec)
    result = eng.ask("hello")
    assert result["answer"] == "one-shot answer"
    assert "kwargs" not in rec  # chat engine was never built


def test_ask_with_history_uses_chat_engine():
    rec = {}
    eng = _make_engine(rec)
    result = eng.ask(
        "what about its textures?",
        history=[{"role": "user", "content": "the hero asset"}],
    )
    assert result["answer"] == "chat answer with context"
    # chat engine built with the configured mode + memory
    assert rec["kwargs"]["memory"] is not None
    assert "chat_mode" in rec["kwargs"]


def test_ask_returns_real_citations_from_source_nodes():
    """Citations come from response.source_nodes — real file + snippet."""
    eng = DocEngine.__new__(DocEngine)
    node = SimpleNamespace(
        metadata={"file_name": "naming.md"},
        get_content=lambda: "  All   textures   must use PascalCase.  ",
    )
    eng.query_engine = SimpleNamespace(
        query=lambda q: _FakeResponse("Use PascalCase.", nodes=[node])
    )
    result = eng.ask("naming?")
    assert result["citations"] == [
        {"source_file": "naming.md", "snippet": "All textures must use PascalCase."}
    ]
