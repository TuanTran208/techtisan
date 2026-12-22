---
name: httptools-venv-gotcha
description: Fix for httptools corruption / venv .pyd lock errors after uv sync on Windows
metadata: 
  node_type: memory
  type: reference
  originSessionId: 20ce33b1-70ae-4297-b498-1a3a4f7f807d
  modified: 2026-07-21T13:54:24.336Z
---

On Windows, running `uv sync` (add/remove deps) while a uvicorn or chainlit process is running fails with **"Access is denied"** on a locked `.pyd` (e.g. httptools). Kill the running server processes first, then re-run `uv sync`.

If uninstall/reinstall churn corrupts httptools — symptom at server startup: **`module 'httptools' has no attribute 'HttpRequestParser'`** — fix with:

```
uv pip install --force-reinstall httptools
```

**How to apply:** before `uv sync`, stop any `uv run uvicorn ...` / `uv run chainlit ...` processes. Run commands: API = `uv run uvicorn src.api.server:app --port 8000`; web = `uv run chainlit run src/clients/web_app.py -w`.
