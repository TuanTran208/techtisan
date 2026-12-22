"""API-level tests for /ask — verifies history flows through to the engine.

Uses FastAPI's TestClient with a fake engine so no real LLM/index is touched.
``lifespan`` builds the real engine at startup, so we drive the app without the
lifespan context (call the routes against a patched ``get_engine``).
"""
import src.api.server as server
from fastapi.testclient import TestClient


class _FakeEngine:
    def __init__(self):
        self.calls = []

    def ask(self, query, history=None):
        self.calls.append((query, history))
        return {
            "answer": f"answer to {query}",
            "citations": [{"source_file": "doc.md", "snippet": "evidence"}],
        }

    def summarize(self, doc):
        return {"answer": f"summary of {doc}", "citations": []}

    def checklist(self, task):
        return {"answer": f"checklist for {task}", "citations": []}


def _client(monkeypatch):
    fake = _FakeEngine()
    monkeypatch.setattr(server, "get_engine", lambda: fake)
    # Bypass lifespan (which would build the real engine) by using the app directly.
    client = TestClient(server.app)
    client.app.router.lifespan_context = None  # type: ignore[attr-defined]
    return client, fake


def test_ask_one_shot_no_history(monkeypatch):
    """Maya/Unreal-style call: no history field -> engine gets empty history."""
    fake = _FakeEngine()
    monkeypatch.setattr(server, "get_engine", lambda: fake)
    resp = server.ask(server.AskRequest(query="naming rules?"))
    assert resp.answer == "answer to naming rules?"
    assert resp.citations[0].source_file == "doc.md"
    assert fake.calls[0] == ("naming rules?", [])


def test_ask_passes_history_through(monkeypatch):
    fake = _FakeEngine()
    monkeypatch.setattr(server, "get_engine", lambda: fake)
    req = server.AskRequest(
        query="what about its textures?",
        history=[
            {"role": "user", "content": "the hero asset"},
            {"role": "assistant", "content": "lives in /assets/hero"},
        ],
    )
    resp = server.ask(req)
    assert resp.answer.startswith("answer to")
    _, history = fake.calls[0]
    assert len(history) == 2
    assert history[0].role == "user"
    assert history[1].content == "lives in /assets/hero"


def test_ask_http_roundtrip_backward_compatible(monkeypatch):
    """Full HTTP POST with only {query} still works (backward-compatible)."""
    client, fake = _client(monkeypatch)
    r = client.post("/ask", json={"query": "hello"})
    assert r.status_code == 200
    body = r.json()
    assert body["answer"] == "answer to hello"
    assert body["citations"] == [{"source_file": "doc.md", "snippet": "evidence"}]
    assert fake.calls[0] == ("hello", [])


def test_ask_http_roundtrip_with_history(monkeypatch):
    client, fake = _client(monkeypatch)
    r = client.post(
        "/ask",
        json={
            "query": "follow up",
            "history": [{"role": "user", "content": "prior"}],
        },
    )
    assert r.status_code == 200
    _, history = fake.calls[0]
    assert history[0].content == "prior"
