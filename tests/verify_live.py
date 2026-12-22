"""Live end-to-end verification against a RUNNING techtisan API (real LLM + index).

This is NOT part of the offline pytest suite — it makes real API calls and needs
the service running with a valid API key. Run it like::

    # terminal 1
    uv run uvicorn src.api.server:app --port 8000
    # terminal 2
    uv run python tests/verify_live.py

It checks:
  1. /health is ok
  2. one-shot /ask (no history) still returns answer + real citations  [backward-compat]
  3. context /ask (with history) resolves a pronoun follow-up            [memory]
  4. /summarize and /checklist still work
Exit code is non-zero if any check fails.
"""
import os
import sys
import urllib.request
import json

API_URL = os.environ.get("TECHTISAN_API_URL", "http://localhost:8000")
TIMEOUT = 120

_passed = 0
_failed = 0


def _post(path, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{API_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get(path):
    with urllib.request.urlopen(f"{API_URL}{path}", timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check(name, cond, detail=""):
    global _passed, _failed
    if cond:
        _passed += 1
        print(f"  PASS  {name}")
    else:
        _failed += 1
        print(f"  FAIL  {name}  {detail}")


def main():
    print(f"Verifying techtisan at {API_URL}\n")

    # 1. health
    print("[1] health")
    try:
        h = _get("/health")
        check("health ok", h.get("status") == "ok", h)
    except Exception as exc:  # noqa: BLE001
        check("service reachable", False, exc)
        print("\nService not reachable — start it first. Aborting.")
        return 1

    # 2. one-shot /ask (no history) — backward compatibility
    print("[2] one-shot /ask (no history)")
    r = _post("/ask", {"query": "What are the naming conventions for exports?"})
    check("has answer", bool(r.get("answer")), r)
    cites = r.get("citations", [])
    check("has real citations", len(cites) > 0, cites)
    if cites:
        check(
            "citation has source_file + non-empty snippet",
            all(c.get("source_file") and c.get("snippet") for c in cites),
            cites,
        )
        check(
            "no placeholder citation text",
            all("Retrieved Context" not in c.get("snippet", "") for c in cites),
            cites,
        )
    print("    answer:", (r.get("answer", "")[:120] + "...").replace("\n", " "))

    # 3. memory: seed history, then ask a pronoun follow-up
    print("[3] context /ask (with history) — pronoun follow-up")
    q1 = "What are the texture naming conventions?"
    a1 = _post("/ask", {"query": q1}).get("answer", "")
    history = [
        {"role": "user", "content": q1},
        {"role": "assistant", "content": a1},
    ]
    follow = _post(
        "/ask",
        {"query": "And what file format should they use?", "history": history},
    )
    check("follow-up has answer", bool(follow.get("answer")), follow)
    print("    follow-up:", (follow.get("answer", "")[:160] + "...").replace("\n", " "))
    print("    (manually confirm the follow-up stayed on the topic from history)")

    # 4. summarize + checklist still work
    print("[4] /summarize and /checklist")
    s = _post("/summarize", {"doc": "all"})
    check("summarize has answer", bool(s.get("answer")), s)
    c = _post("/checklist", {"task": "publish a scene"})
    check("checklist has answer", bool(c.get("answer")), c)

    print(f"\n{_passed} passed, {_failed} failed")
    return 1 if _failed else 0


if __name__ == "__main__":
    sys.exit(main())
