---
name: always-write-tests
description: Write test cases for the work — offline pytest plus a live verification script
metadata:
  type: feedback
---

Always write **test cases** for the work produced. Follow the existing layout: offline `pytest` tests under `tests/` that mock the LLM/index and `urllib` (no network, no API key), plus a separate live E2E verification script when the change touches runtime behavior.

**Why:** the user explicitly wants test/verification files written as part of delivering work, not as an afterthought.

**How to apply:** add or extend tests in `tests/` (`uv run pytest tests/ -q`), keeping them offline via mocks/fakes. For end-to-end confidence, add or update a live script like `tests/verify_live.py` (run manually against a running API). See [[test-suite-layout]] for the current suite. Related: [[plan-and-checklist-first]].
