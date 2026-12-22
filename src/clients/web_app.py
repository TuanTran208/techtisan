"""Chainlit thin client for techtisan.

A ChatGPT-style chat over the central FastAPI service. It talks to the service
over HTTP only — it does **not** import the engine or any heavy libs. Conversation
memory lives here (client-side): the per-session message history is sent to the API
on each turn via the optional ``history`` field on ``/ask``.

Run with::

    uv run chainlit run src/clients/web_app.py -w

Slash commands (one-shot, not added to chat memory):
    /summarize [doc|all]
    /checklist <task>
"""
import os
import re
import sys
from pathlib import Path

import chainlit as cl
import requests

# Reuse the shared config for the API URL (config-driven, no magic constants).
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
try:
    from src.core.config import config

    API_URL = config.API_URL
except Exception:  # pragma: no cover - fallback if run outside the repo layout
    API_URL = os.environ.get("TECHTISAN_API_URL", "http://localhost:8000")

REQUEST_TIMEOUT = 120


def format_inline_citations(text: str, citations: list) -> str:
    """Replace numeric markers like ``[1]`` in the answer with the source file name."""
    if not citations:
        return text

    def match_replacer(match):
        idx = int(match.group(1)) - 1
        if 0 <= idx < len(citations):
            source_name = citations[idx].get("line_range", "Unknown Guide")
            return f" `[{source_name}]`"
        return match.group(0)

    return re.sub(r"\[(\d+)\]", match_replacer, text)


def call_api(path: str, payload: dict) -> dict:
    """POST to the techtisan service and return the parsed JSON response."""
    resp = requests.post(f"{API_URL}{path}", json=payload, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def _citation_elements(citations: list) -> list:
    """Build side-panel source elements from an answer's citations."""
    elements = []
    for cite in citations:
        source_name = cite.get("source_file", "Unknown")
        snippet = cite.get("snippet", "")
        if snippet:
            elements.append(
                cl.Text(name=source_name, content=snippet, display="side")
            )
    return elements


async def _send_answer(response: dict) -> None:
    """Render an answer + its real citations as a Chainlit message."""
    answer = response.get("answer", "")
    citations = response.get("citations", [])
    content = format_inline_citations(answer, citations)
    elements = _citation_elements(citations)
    if citations:
        names = ", ".join(c.get("source_file", "Unknown") for c in citations)
        content += f"\n\n**📖 Sources:** {names}"
    await cl.Message(content=content, elements=elements).send()


@cl.on_chat_start
async def on_chat_start() -> None:
    cl.user_session.set("history", [])
    await cl.Message(
        content=(
            "👋 **Production Pipeline Assistant**\n\n"
            "Ask me anything about the pipeline docs — I remember the conversation, "
            "and every answer cites its sources.\n\n"
            "You can also use:\n"
            "- `/summarize [doc|all]` — summarize a guide (or everything)\n"
            "- `/checklist <task>` — a pre-publish checklist for a task"
        )
    ).send()


@cl.on_message
async def on_message(message: cl.Message) -> None:
    text = (message.content or "").strip()

    # --- Slash commands: one-shot, not part of the conversation memory. ---
    if text.startswith("/summarize"):
        doc = text[len("/summarize"):].strip() or "all"
        try:
            await _send_answer(call_api("/summarize", {"doc": doc}))
        except requests.RequestException as exc:
            await cl.Message(
                content=f"⚠️ Could not reach the service at {API_URL}: {exc}"
            ).send()
        return

    if text.startswith("/checklist"):
        task = text[len("/checklist"):].strip()
        if not task:
            await cl.Message(
                content="Usage: `/checklist <what you're about to do>`"
            ).send()
            return
        try:
            await _send_answer(call_api("/checklist", {"task": task}))
        except requests.RequestException as exc:
            await cl.Message(
                content=f"⚠️ Could not reach the service at {API_URL}: {exc}"
            ).send()
        return

    # --- Conversational Ask, with client-side memory. ---
    history = cl.user_session.get("history") or []
    try:
        response = call_api("/ask", {"query": text, "history": history})
    except requests.RequestException as exc:
        await cl.Message(
            content=f"⚠️ Could not reach the service at {API_URL}: {exc}"
        ).send()
        return

    await _send_answer(response)

    # Record the turn so the next question carries context.
    history.append({"role": "user", "content": text})
    history.append({"role": "assistant", "content": response.get("answer", "")})
    cl.user_session.set("history", history)
