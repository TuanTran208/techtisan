"""Tests for the Maya/Unreal thin clients' session memory.

Both clients keep a module-level ``_history`` and send it on each ``ask``. We mock
``urllib.request.urlopen`` so nothing hits the network, and assert:
  - the pre-call history is sent (current turn is not duplicated),
  - the turn is recorded after a successful call,
  - ``reset()`` clears the history.
"""
import io
import json

import pytest

from src.clients import maya_client, unreal_client


class _FakeHTTPResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


@pytest.fixture(params=[maya_client, unreal_client], ids=["maya", "unreal"])
def client(request, monkeypatch):
    mod = request.param
    sent = {}

    def fake_urlopen(req, timeout=None):
        sent["url"] = req.full_url
        sent["body"] = json.loads(req.data.decode("utf-8"))
        payload = {"answer": "PascalCase for textures", "citations": []}
        return _FakeHTTPResponse(json.dumps(payload).encode("utf-8"))

    monkeypatch.setattr(mod.urllib.request, "urlopen", fake_urlopen)
    mod.reset()  # start clean
    yield mod, sent
    mod.reset()  # don't leak state across params


def test_first_call_sends_empty_history(client):
    mod, sent = client
    mod.ask("what are the texture naming rules?")
    assert sent["body"]["history"] == []
    assert sent["url"].endswith("/ask")


def test_history_accumulates_across_calls(client):
    mod, sent = client
    mod.ask("first question")
    # second call should send the first Q + A as history (not the current turn)
    mod.ask("follow up about its textures")
    history = sent["body"]["history"]
    assert history == [
        {"role": "user", "content": "first question"},
        {"role": "assistant", "content": "PascalCase for textures"},
    ]


def test_reset_clears_history(client):
    mod, sent = client
    mod.ask("first")
    mod.reset()
    mod.ask("fresh topic")
    assert sent["body"]["history"] == []


def test_ask_returns_parsed_result(client):
    mod, _ = client
    result = mod.ask("q")
    assert result["answer"] == "PascalCase for textures"
