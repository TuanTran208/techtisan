# Techtisan — Pipeline Documentation Assistant (Implementation Plan)

## Context — why we're building this

Many new artists are joining the project and cannot read every PDF/Markdown guide
(rigging rules, naming conventions, FX/HDA conventions, code style, IT security). We want a
NotebookLM-style agent that **summarizes** docs, **answers questions with citations** (shows
*which* document it used), and helps an artist know **what to do before publishing a scene**.
It must be reachable from **Web**, **Maya**, and **Unreal**.

**Key architectural decision (approved):** We do NOT run three frameworks at once.
- **RAG** is the *technique* — the core behavior.
- **LlamaIndex** is the *one engine* that implements RAG + citations + PDF (phase 1).
- **LangChain** is deferred to *phase 2*, only for real pipeline actions, behind the same API.

**Long-term goal (shapes phase 1, built in phase 2):** techtisan should eventually not just
*answer* but *help artists modify their scene* (rename joints to convention, fix naming, set
up workspaces) — via **MCP tools** exposed by Maya/Unreal. Phase 1 must leave room for this:
the API response contract and router are designed so an action/tool-call result can be added
without breaking Q&A. **We build no action/MCP logic now** — focus stays on Q&A + citations.

**Serving model (approved):** One central **FastAPI** service holds the index + agent.
Web/Maya/Unreal are thin HTTP clients — no heavy libs inside the DCCs. Index loads once.

---

## Target architecture

```
   Web (Streamlit)  ┐
   Maya   (requests)├──HTTP──►  FastAPI Service (src/api/server.py)
   Unreal (requests)┘          ├── POST /ask        → answer + citations
                               ├── POST /summarize  → doc digest
                               ├── POST /checklist   → pre-publish checklist + cites
                               └── GET  /health
                                        │
                              ┌─────────▼──────────┐
                              │  Core Engine        │  src/core/engine.py
                              │  (LlamaIndex)       │  (refactor of LlamaIndexEngine)
                              └─────────┬───────────┘
                              docs: src/doc/*  index: src/storage/``
```

---

## Proposed file layout

```
src/
  core/
    config.py        # loads API keys/URLs/model from env (no hardcoded secrets)
    engine.py        # NEW  - DocEngine: LlamaIndex load/index + ask/summarize/checklist
  api/
    server.py        # NEW  - FastAPI app + endpoints
    schemas.py       # NEW  - Pydantic request/response models
  clients/
    web_app.py       # NEW  - Streamlit thin client (calls API)
    maya_client.py   # NEW  - minimal example: POST /ask from Maya, print result
    unreal_client.py # NEW  - minimal example: POST /ask from Unreal, print result
  doc/               # unchanged (source documents)
  storage/           # index cache (regenerated)
  agent.py           # kept for reference; logic migrated into core/engine.py
  ui/                # kept for reference; superseded by clients/
```

---

## Step-by-step implementation

### Step 1 — Config & secrets (`src/core/config.py`) — DONE
- Read `OPENAI_BASE_URL`, `MLASS_API_KEY`, model names from environment (with a `.env`
  loaded via `python-dotenv`), instead of the hardcoded key in `agent.py`.
- `.env` is git-ignored; `.env.example` provided.

### Step 2 — Core engine (`src/core/engine.py`)
- Refactor existing `LlamaIndexEngine` into a `DocEngine` class that reads from `config`.
- Keep its working index build/load and citation extraction.
- **Fixes:**
  - PDF ingestion: `SimpleDirectoryReader` already reads PDFs; `pymupdf` improves
    text/table extraction so complex PDF layouts work.
  - Improve citations: include a short retrieved-text snippet per source (real evidence)
    instead of the `"Retrieved Context"` placeholder.
- Add three methods:
  - `ask(query)` → `{answer, citations[]}`.
  - `summarize(doc_name | "all")` → digest of one/all docs.
  - `checklist(task)` → retrieval-backed pre-publish checklist + citations.
- Load the engine **once** (module singleton) so the index isn't rebuilt per request.

### Step 3 — API service (`src/api/server.py` + `schemas.py`)
- FastAPI app with `POST /ask`, `POST /summarize`, `POST /checklist`, `GET /health`.
- Pydantic models in `schemas.py` for stable request/response contracts.
- Instantiate `DocEngine` once at startup (lifespan).
- Run with `uvicorn`.

### Step 4 — Web thin client (`src/clients/web_app.py`)
- Port `ui/app.py` to call the API via `requests` instead of importing the agent.
- **Fixes:**
  - Remove debug `st.markdown("test")` — render the real answer.
  - Fix citation gate: match on the API's response field, not the brittle
    `resolved_by == "LlamaIndex"` string.
  - Keep `format_inline_citations()` — wire it to real data.

### Step 5 — Maya & Unreal thin clients
- ~20-line scripts using `requests`/`urllib` to POST to the service and print the answ``er +
  citations. Reference snippets artists paste into Maya's script editor / Unreal's Python
  console. No heavy deps in the DCC.

### Step 6 — Dependencies (`pyproject.toml`)
- **Added:** `fastapi`, `uvicorn`, `python-dotenv`, `pymupdf`, `requests`.
- **Kept:** `llama-index*`, `openai`, `streamlit`, `pyside6`, `langchain`,
  `langchain-community` (unused in phase 1, retained for phase 2).

### Step 7 — Phase 2 stub (documented, not built now)
**Vision:** techtisan is not only a Q&A support tool — later it should **help artists modify
their scene** (e.g. "rename these joints to match the convention", "fix this asset's naming",
"set up my Unreal workspace"). Answering and acting live in the same assistant.

- **MCP-first for actions.** Expose scene operations as **MCP tools** (Model Context Protocol)
  rather than ad-hoc endpoints. Maya and Unreal each run a small MCP server exposing safe
  scene ops (query/select/rename/validate); techtisan calls them as tools.
- Orchestration (LangChain/LangGraph or a direct tool-calling loop) is added **behind the
  same API** — phase-1 frontends do not change because they only speak HTTP.
- **Phase-1 requirement to keep this open:** design the response contract and the router so
  an `action`/`tool_call` result type can be added without breaking `/ask`. Do not build any
  action logic now.

---

## Verification (end-to-end)

1. **Index builds:** delete `src/storage/`, start service → logs show index rebuilt from
   `src/doc/`.
2. **/health** returns `{status: ok}`.
3. **/ask** `"Show me the joint naming"` → answer cites `anim-rigging-rules.md` with a real
   text snippet (not the old placeholder).
4. **/summarize** `"anim-rigging-rules.md"` → short correct digest.
5. **/checklist** `"publish a scene"` → concrete steps, each with a source citation.
6. **PDF:** drop a table-heavy PDF into `src/doc/`, rebuild, ask about a table value → answer
   pulls from the PDF.
7. **Web client:** Streamlit renders answer + inline citation (no "test" text).
8. **Maya/Unreal:** run each client snippet → prints the same answer the web UI shows.

---

## Open questions (non-blocking)

- Where will the service run — your workstation (`http://localhost:8000`) or a shared
  server? Affects the default URL baked into the Maya/Unreal client snippets. Default to
  `localhost:8000`, overridable by an env var (`TECHTISAN_API_URL`).