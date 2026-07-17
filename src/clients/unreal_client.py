"""Minimal Unreal client for techtisan.

Reference snippet an artist pastes into Unreal's Python console (Output Log →
Python). Uses only ``urllib`` from the standard library — no extra deps inside
Unreal. It POSTs a question to the central service and prints the answer + citations.

Set the service URL with the TECHTISAN_API_URL env var if it isn't localhost:8000.
"""
import json
import os
import urllib.request

API_URL = os.environ.get("TECHTISAN_API_URL", "http://localhost:8000")


def ask(query):
    """Ask the techtisan service a question; returns the parsed response dict."""
    data = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        f"{API_URL}/ask",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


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
