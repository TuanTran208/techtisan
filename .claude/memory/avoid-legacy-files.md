---
name: avoid-legacy-files
description: Two legacy files in the repo violate CLAUDE.md — do not build on or copy from them
metadata: 
  node_type: memory
  type: project
  originSessionId: 20ce33b1-70ae-4297-b498-1a3a4f7f807d
  modified: 2026-07-21T13:54:19.366Z
---

Two files are legacy landmines — do not build on or copy their patterns:

- `src/agent.py` — contains a hardcoded API key (left in place intentionally per CLAUDE.md). Never import it into new code, never copy the key pattern. Read config via `src/core/config.py` instead.
- `src/ui/app_chainlit.py` — an exploratory Chainlit file that violates CLAUDE.md: imports `agent.PipelineRouterAgent` (the hardcoded-key module), uses phase-2 routing/`execution_steps`, and uses a `content` citation key instead of `snippet`. The real web client is `src/clients/web_app.py`.

**How to apply:** the active, compliant web client is `src/clients/web_app.py` (Chainlit thin client). If touching the web UI, work there — not `src/ui/app_chainlit.py`. Related: [[conversation-memory-is-client-side]].
