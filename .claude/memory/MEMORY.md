# techtisan memory

## How to work (feedback)
- [Memory practices](memory-practices.md) — store memory in project `.claude/memory/`, always & compact
- [Plan and checklist first](plan-and-checklist-first.md) — detailed plan + task checklist before executing
- [Always write tests](always-write-tests.md) — offline pytest + live verification script for every change

## Project facts
- [Conversation memory is client-side](conversation-memory-is-client-side.md) — clients hold history, engine stays stateless; why /ask has an optional `history` field
- [Avoid legacy files](avoid-legacy-files.md) — `src/agent.py` (hardcoded key) and `src/ui/app_chainlit.py` (violates CLAUDE.md) are landmines; real web client is `src/clients/web_app.py`
- [httptools / venv gotcha](httptools-venv-gotcha.md) — kill servers before `uv sync`; force-reinstall fix for httptools corruption on Windows
- [Test suite layout](test-suite-layout.md) — offline pytest in `tests/`, separate live E2E `verify_live.py`; run commands
