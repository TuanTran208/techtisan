"""Minimal Unreal client for techtisan.

Reference snippet an artist pastes into Unreal's Python console (Output Log →
Python). Uses only ``urllib`` from the standard library — no extra deps inside
Unreal. It POSTs a question to the central service and prints the answer + citations.

The Unreal Python session stays alive, so this keeps a module-level conversation
history and sends it with each question — follow-up questions remember context.
Call ``reset()`` to start a fresh topic.

Set the service URL with the TECHTISAN_API_URL env var if it isn't localhost:8000.
"""
import json
import os
import urllib.request

API_URL = os.environ.get("TECHTISAN_API_URL", "http://localhost:8000")

# Conversation history for this session (client-side memory).
_history = []


def reset():
    """Clear the conversation history and start a fresh topic."""
    _history.clear()


def ask(query):
    """Ask the techtisan service a question; returns the parsed response dict.

    Sends the running conversation history so answers remember context.
    """
    data = json.dumps({"query": query, "history": _history}).encode("utf-8")
    req = urllib.request.Request(
        f"{API_URL}/ask",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    # Record the turn so the next question carries context.
    _history.append({"role": "user", "content": query})
    _history.append({"role": "assistant", "content": result.get("answer", "")})
    return result


def print_answer(query):
    """Ask and pretty-print the answer with its source citations."""
    result = ask(query)
    print("\n=== techtisan ===")
    print(result.get("answer", ""))
    for cite in result.get("citations", []):
        print(f"  [doc] {cite.get('source_file', 'Unknown')}: {cite.get('snippet', '')}")


if __name__ == "__main__":
    # Example: run directly to smoke-test from a terminal.
    print_answer("How do I set up my Unreal workspace?")
