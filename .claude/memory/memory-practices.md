---
name: memory-practices
description: How and where to store memory for this project — project-local, always, and compact
metadata:
  type: feedback
---

Always store memory files in the **project directory** at `E:\MyProject\techtisan\.claude\memory\`, NOT the global Claude config dir (`~/.claude/projects/...`). Keep each memory file **compact**: one fact per file, tight frontmatter, and a short body — no rambling. Maintain `MEMORY.md` as a one-line-per-memory index.

**Why:** the user wants memory to live with the repo (single source of truth, shareable/visible in the tree), and prefers concise notes over verbose ones.

**How to apply:** when saving any memory, write it under the project `.claude/memory/` folder and add a one-line pointer to `MEMORY.md`. Before creating a new file, check for an existing one that covers the same fact and update it instead of duplicating. Trim anything already captured by the code or CLAUDE.md. Always save memory as work progresses rather than waiting to be asked.
