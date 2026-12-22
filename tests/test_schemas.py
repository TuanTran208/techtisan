"""Contract tests for the API schemas.

The ``/ask`` request/response shape is a public contract for the Web/Maya/Unreal
clients. These tests pin the backward-compatible addition of the optional
``history`` field.
"""
from src.api.schemas import AnswerResponse, AskRequest, ChatTurn, Citation


def test_ask_request_defaults_to_empty_history():
    """A one-shot caller (Maya/Unreal) may omit history entirely."""
    req = AskRequest(query="What are the FBX naming rules?")
    assert req.query == "What are the FBX naming rules?"
    assert req.history == []


def test_ask_request_accepts_history_dicts():
    """Clients send history as plain role/content dicts."""
    req = AskRequest(
        query="what about its textures?",
        history=[
            {"role": "user", "content": "tell me about the hero asset"},
            {"role": "assistant", "content": "It lives in /assets/hero."},
        ],
    )
    assert len(req.history) == 2
    assert isinstance(req.history[0], ChatTurn)
    assert req.history[0].role == "user"
    assert req.history[1].content == "It lives in /assets/hero."


def test_chat_turn_requires_role_and_content():
    turn = ChatTurn(role="assistant", content="hi")
    assert turn.role == "assistant"
    assert turn.content == "hi"


def test_answer_response_shape_unchanged():
    """Response still carries answer + citations (source_file + snippet)."""
    resp = AnswerResponse(
        answer="Use PascalCase.",
        citations=[Citation(source_file="naming.md", snippet="All textures PascalCase")],
    )
    assert resp.answer == "Use PascalCase."
    assert resp.citations[0].source_file == "naming.md"
    assert resp.citations[0].snippet == "All textures PascalCase"


def test_citation_snippet_defaults_empty():
    c = Citation(source_file="x.md")
    assert c.snippet == ""
