# Session summary — Streamlit → Chainlit + conversation memory

**Date:** 2026-07-21
**Goal:** Replace the Streamlit web client with a Chainlit chat UI that remembers
conversation context, and give the Maya/Unreal clients the same memory — without
breaking the `/ask` contract or the thin-client / stateless-engine architecture.

---

## What changed

| File | Change |
|---|---|
| `src/clients/web_app.py` | **Rewritten** as a Chainlit thin client: per-session chat with memory, side-panel citations, `/summarize` + `/checklist` slash commands. HTTP-only (no engine imports). |
| `src/api/schemas.py` | Added `ChatTurn` model + **optional** `history` field on `AskRequest` (backward-compatible — new field, nothing renamed/removed). |
| `src/core/engine.py` | `ask(query, history=None)`: no history → one-shot `query_engine.query()` (unchanged); history present → `index.as_chat_engine(...)` with a `ChatMemoryBuffer` rebuilt per request. Added `_build_memory` staticmethod. Citations reused. |
| `src/api/server.py` | `/ask` route passes `request.history` through to the engine. |
| `src/core/config.py` + `.env.example` | New tunables `CHAT_MODE` (`condense_plus_context`) and `MEMORY_TOKEN_LIMIT` (`3000`) — no magic constants. |
| `src/clients/maya_client.py`, `src/clients/unreal_client.py` | Module-level `_history` + `reset()`; each `ask()` sends pre-call history and appends the user+assistant turns after a successful response. |
| `pyproject.toml` | Removed `streamlit`; added `pytest` dev dependency group. `chainlit` already present. |
| `chainlit.md` | techtisan welcome screen (chat, `/summarize`, `/checklist`, citations). |
| `tests/` | New offline suite (24 tests) + `verify_live.py` E2E script. |
| `.claude/memory/` | Project-local memory: working-practice feedback + project facts (see `MEMORY.md`). |

---

## Features done ✅

- **ChatGPT-style web chat** (Chainlit) that remembers context across turns per session.
- **Conversation memory for all three clients** — Web, Maya, Unreal (client-side history,
  `reset()` to start a fresh topic).
- **Real citations preserved** — `source_file` + `snippet` from `source_nodes`, shown in a
  Chainlit side panel. No `"Retrieved Context"` placeholder, no `st.markdown("test")`.
- **Backward-compatible `/ask`** — callers that omit `history` get the original one-shot path.
- **Slash commands** — `/summarize [doc|all]` and `/checklist <task>`, run one-shot (not
  added to memory).
- **Config-driven** — chat mode + memory token limit via `Config` with env overrides.
- **Tests** — 24 offline (mocked, no network/key) all passing; live E2E script (8/8 passed
  against a running API, including a pronoun follow-up that correctly resolved from context).

---

## What's missing / not done ❌

- **Streaming responses** — answers render whole, not token-by-token. Chainlit supports
  `cl.Message(...).stream_token(...)`; not wired up.
- **Memory persistence** — history lives only in the live session (Chainlit user session /
  DCC Python process). Restarting loses it; no DB/data-layer store.
- **Web UI `reset`/new-chat control** — the DCC clients have `reset()`, but the web app
  relies on a fresh Chainlit session to clear history; no explicit in-chat reset command.
- **Auth / multi-user isolation** — no login; fine for local/single-user, not hardened.
- **Memory-token-limit trimming verification** — `MEMORY_TOKEN_LIMIT` is configured but
  behavior at overflow isn't covered by a dedicated test.
- **`.gitignore` decision for `.claude/memory/`** — currently untracked-but-visible; not yet
  decided whether to commit or ignore.
- **Not committed** — all changes are in the working tree; nothing has been committed to git.

---

## Next features (candidates for this section)

1. **Streaming** — stream tokens into the Chainlit message for a live typing feel.
2. **`/reset` (or "New chat") in the web client** — clear session history without reload;
   mirror the DCC `reset()`.
3. **Persistent chat history** — optional store so sessions survive restarts (Chainlit data
   layer or a lightweight local store), config-gated.
4. **Memory-overflow test** — add a test proving old turns are trimmed at
   `MEMORY_TOKEN_LIMIT` without breaking answers.
5. **Show history depth / context indicator** — small UI hint of how many prior turns are
   in play.
6. **Decide `.claude/memory/` git policy** — commit (team-shared) or ignore (personal).

> **Phase-2 boundary:** action / tool-call / MCP / LangChain orchestration stays out of
> scope. `AnswerResponse` keeps room for a future `action` field but we don't add it now.

---

## How to run

```bash
uv run uvicorn src.api.server:app --port 8000     # API
uv run chainlit run src/clients/web_app.py -w --host 0.0.0.0 --port 8501      # web chat client
uv run pytest tests/ -q                            # offline tests
uv run python tests/verify_live.py                 # live E2E (needs API running + key)
```
