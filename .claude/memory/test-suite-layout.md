---
name: test-suite-layout
description: "Where the tests live, how they stay offline, and the separate live E2E script"
metadata: 
  node_type: memory
  type: project
  originSessionId: 20ce33b1-70ae-4297-b498-1a3a4f7f807d
  modified: 2026-07-21T13:54:30.633Z
---

Tests live in `tests/` (pytest, added as a dev dependency group in `pyproject.toml`). Run: `uv run pytest tests/ -q`. All 24 offline tests mock the LLM/index and `urllib` so they never hit the network or need an API key:

- `test_schemas.py` — `/ask` contract backward-compat (optional `history`).
- `test_engine_memory.py` — `_build_memory` role mapping + `ask()` one-shot vs chat branching; builds `DocEngine.__new__(DocEngine)` with fake query_engine/index to skip the real LLM.
- `test_server_ask.py` — FastAPI `TestClient` + monkeypatched fake engine; history pass-through.
- `test_dcc_clients.py` — Maya/Unreal session memory, mocking `urllib.request.urlopen`.

`tests/verify_live.py` is **separate** — a live E2E script (NOT part of the pytest suite) that hits a running API with a real key. Run it manually: `uv run python tests/verify_live.py`. See [[httptools-venv-gotcha]] for run commands.
