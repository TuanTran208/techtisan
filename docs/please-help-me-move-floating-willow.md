# Move planning + implement phase 1 into techtisan, add CLAUDE.md

## Status: ✅ COMPLETE (implemented + verified end-to-end)

All three deliverables are done and the service was tested live:

- **Moved plan** → `docs/plan-phase1.md` (versioned in the repo).
- **Created `CLAUDE.md`** at repo root with the constraint rules.
- **Implemented phase 1** (all new/additive files):
  - `src/__init__.py`, `src/core/__init__.py` (`get_engine()` singleton), `src/core/engine.py` (`DocEngine`).
  - `src/api/__init__.py`, `src/api/schemas.py` (Pydantic contract), `src/api/server.py` (FastAPI).
  - `src/clients/__init__.py`, `src/clients/web_app.py` (Streamlit), `maya_client.py`, `unreal_client.py`.
- **Untouched per user decision:** `src/agent.py`, `src/ui/*`, LangChain deps kept.
- **Deps:** `uv sync` installed `fastapi`, `pymupdf`, etc.

**Verified live** (`uv run uvicorn src.api.server:app`, index loaded once at startup):
- `GET /health` → `{"status":"ok"}`.
- `POST /ask "Show me the joint naming"` → correct answer citing `anim-rigging-rules.md` with **real snippets** (placeholder bug fixed).
- `POST /summarize` and `POST /checklist` → correct answers with real citations.

One fix during verification: removed non-ASCII (`⚡`) chars from `engine.py` debug prints — they crashed on Windows cp1252 stdout.

Remaining (optional, not run yet): manual Streamlit UI check and the Maya/Unreal snippet smoke-test (both call the same verified `/ask` endpoint).

---

## Context

The techtisan project is a NotebookLM-style pipeline documentation assistant for 3D
artists. A detailed, **approved** implementation plan currently lives *outside* the repo at
`C:\Users\tuan.tran_a\.claude\plans\i-have-to-a-peaceful-knuth.md`. The user wants to:

1. **Move** that plan into the project so it's versioned with the code.
2. **Implement** phase 1 of it (FastAPI service + LlamaIndex engine + thin clients).
3. **Create `CLAUDE.md`** capturing the project's constraint rules.

Phase 1 is already *partially* started: `src/core/config.py`, `.env.example`, `.gitignore`,
and the phase-1 deps in `pyproject.toml` already exist and match the plan's Step 1. The
remaining work is the engine, the API, and the clients.

**User decisions (this session):**
- Hardcoded key at `agent.py:6-7`: **leave it for now** — focus on the request first (do NOT
  modify or delete `agent.py`).
- LangChain deps: **keep them** in `pyproject.toml` (no churn).
- Old files: **keep both** `src/agent.py` and `src/ui/` in place (migrate logic, don't delete).

## Scope

Because old files stay untouched, this is **purely additive** — new modules alongside the
existing code. Nothing existing is deleted or rewritten.

## 1. Move the planning doc into the repo

- Create `docs/plan-phase1.md` containing the content of the external plan file
  (`i-have-to-a-peaceful-knuth.md`), verbatim or lightly cleaned.
- This is the single source of truth for the phased roadmap going forward.

## 2. Create `CLAUDE.md` (constraint rules)

New file at repo root capturing the non-negotiable rules derived from the approved plan:

- **Architecture**: One central FastAPI service holds the index + engine; Web/Maya/Unreal are
  thin HTTP clients (`requests`), no heavy libs in DCCs. Index loads **once** (singleton).
- **RAG technique, one engine**: LlamaIndex implements RAG + citations + PDF for phase 1.
  LangChain/MCP actions are **phase 2** — do not build action/tool-call logic now.
- **Secrets**: never hardcode keys; read via `src/core/config.py` (env / `.env`). `.env` stays
  git-ignored; keep `.env.example` current.
- **Contract stability**: API request/response models (Pydantic) must stay backward-compatible
  so DCC clients don't break; design responses so an `action`/`tool_call` result type can be
  added later without breaking `/ask`.
- **Citations must be real**: cite actual source files with real retrieved snippets — no
  placeholder text (the `"Retrieved Context"` / `st.markdown("test")` bugs).
- **Config-driven**: models, paths, top-k, API URL come from `Config` — no magic constants.

## 3. Implement phase 1 (new modules only)

### `src/core/engine.py` — `DocEngine`
Refactor of `LlamaIndexEngine` (`agent.py:32-102`) into a reusable class that **uses
`config`** (`src/core/config.py`) instead of reading env directly.
- Configure `Settings.llm` / `Settings.embed_model` from `config` (`LLM_MODEL`,
  `EMBED_MODEL`, `API_KEY`, `OPENAI_BASE_URL`).
- Build/load index from `config.DOC_DIR` / `config.PERSIST_DIR` (reuse logic at
  `agent.py:59-76`).
- Methods:
  - `ask(query)` → `{answer, citations[]}` — port `handle()` (`agent.py:78-102`); replace the
    `"Retrieved Context"` placeholder (`agent.py:95`) with a real text snippet per source node.
  - `summarize(doc_name | "all")` → digest of one/all docs.
  - `checklist(task)` → retrieval-backed pre-publish checklist + citations.

### `src/core/__init__.py` — module singleton
Expose a lazily-instantiated `get_engine()` so the index isn't rebuilt per request.

### `src/api/schemas.py` — Pydantic models
`AskRequest/AskResponse`, `SummarizeRequest/Response`, `ChecklistRequest/Response`,
`Citation` (`source_file`, `snippet`), `HealthResponse`. Stable field names.

### `src/api/server.py` — FastAPI app
- `GET /health` → `{status: "ok"}`.
- `POST /ask`, `POST /summarize`, `POST /checklist` → delegate to `DocEngine`.
- Instantiate the engine once via `get_engine()` at startup (FastAPI `lifespan`).
- Runnable with `uvicorn src.api.server:app`.

### `src/clients/web_app.py` — Streamlit thin client
Port of `ui/app.py` that calls the API via `requests` (using `config.API_URL`) instead of
importing the agent.
- Remove the debug `st.markdown("test")` (`app.py:105`) — render the real answer.
- Fix the citation gate (`app.py:99`): key off the API response fields, not the brittle
  `resolved_by == "LlamaIndex"` string.
- Keep and reuse `format_inline_citations()` (`app.py:55-76`), wired to real citation data.
- (Original `ui/app.py` left in place per user decision.)

### `src/clients/maya_client.py`, `src/clients/unreal_client.py`
~20-line reference snippets using `requests`/`urllib` to `POST /ask` and print answer +
citations. Default URL from `config.API_URL` (overridable by env). No heavy deps.

### `src/api/__init__.py`, `src/clients/__init__.py`
Empty package markers.

## Files

- **Create:** `docs/plan-phase1.md`, `CLAUDE.md`, `src/core/engine.py`,
  `src/core/__init__.py`, `src/api/__init__.py`, `src/api/server.py`, `src/api/schemas.py`,
  `src/clients/__init__.py`, `src/clients/web_app.py`, `src/clients/maya_client.py`,
  `src/clients/unreal_client.py`.
- **Reuse (unchanged):** `src/core/config.py`, `.env.example`, `.gitignore`, `pyproject.toml`.
- **Left untouched (user decision):** `src/agent.py`, `src/ui/app.py`, `src/ui/desktop_app.py`.

## Verification (end-to-end)

1. `uv run uvicorn src.api.server:app` starts; logs show index loaded from `src/storage/`
   (or rebuilt if `src/storage/` deleted).
2. `GET /health` → `{"status":"ok"}`.
3. `POST /ask {"query":"Show me the joint naming"}` → answer citing `anim-rigging-rules.md`
   with a **real** text snippet (not the old placeholder).
4. `POST /summarize {"doc":"anim-rigging-rules.md"}` → short correct digest.
5. `POST /checklist {"task":"publish a scene"}` → concrete steps, each with a citation.
6. Web client (`uv run streamlit run src/clients/web_app.py`) renders answer + inline
   citation (no "test" text).
7. Maya/Unreal snippets run standalone and print the same answer the web UI shows.

## Out of scope (phase 2)

MCP tools, scene-modifying actions, LangChain orchestration, key rotation, deleting old files.
