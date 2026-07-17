# CLAUDE.md — techtisan constraint rules

techtisan is a NotebookLM-style **pipeline documentation assistant** for 3D artists. It
summarizes docs, answers questions **with citations**, and produces pre-publish checklists.
Reachable from **Web, Maya, and Unreal**.

The full roadmap lives in [`docs/plan-phase1.md`](docs/plan-phase1.md). These are the
non-negotiable rules for working in this repo.

## Architecture

- **One central FastAPI service** (`src/api/server.py`) holds the index + engine.
- **Web / Maya / Unreal are thin HTTP clients** (`requests`/`urllib`). Do **not** import the
  engine or any heavy libs (llama-index, openai) inside a DCC client — they only speak HTTP.
- The engine (index) is **loaded once** as a module singleton (`src/core/get_engine()`),
  never rebuilt per request.
- Source docs live in `src/doc/`; the index cache lives in `src/storage/` (git-ignored,
  regenerated on first run).

## RAG technique, one engine (phase boundaries)

- **RAG is the technique; LlamaIndex is the one engine** implementing RAG + citations + PDF
  in phase 1.
- **Do not build action / tool-call / MCP / LangChain orchestration logic now.** That is
  **phase 2**. LangChain deps stay in `pyproject.toml` but remain unused in phase 1.
- Keep the door open for phase 2: the API response contract must allow adding an
  `action`/`tool_call` result type later **without breaking `/ask`**.

## Secrets

- **Never hardcode API keys or endpoints.** Read everything through `src/core/config.py`
  (env vars, optionally a local `.env`).
- `.env` is git-ignored and must stay that way. Keep `.env.example` current when adding
  config.
- `src/agent.py` currently contains a hardcoded key (legacy, left in place intentionally).
  Do **not** copy that pattern into new code, and do not add new hardcoded secrets.

## API contract stability

- Request/response shapes are **Pydantic models** in `src/api/schemas.py`.
- Field names are a public contract for the DCC clients — keep them
  **backward-compatible**; add fields rather than renaming/removing.

## Citations must be real

- Every answer cites **actual source files** with **real retrieved text snippets** from the
  index — never placeholder strings.
- Do not reintroduce the known legacy bugs: the `"Retrieved Context"` placeholder or the
  `st.markdown("test")` debug line.

## Config-driven, no magic constants

- Models, paths, `top_k`, and the API URL come from `Config` (`src/core/config.py`).
- Add new tunables to `Config` (with an env override + a `.env.example` entry) rather than
  hardcoding literals in the engine, server, or clients.

## Tooling

- This project uses **`uv`**. Run things with `uv run ...`
  (e.g. `uv run uvicorn src.api.server:app`, `uv run streamlit run src/clients/web_app.py`).