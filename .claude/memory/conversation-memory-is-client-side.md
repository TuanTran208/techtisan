---
name: conversation-memory-is-client-side
description: "Why chat memory lives in the clients, not the engine — the key design decision behind /ask history"
metadata: 
  node_type: memory
  type: project
  originSessionId: 20ce33b1-70ae-4297-b498-1a3a4f7f807d
  modified: 2026-07-21T13:54:14.407Z
---

Conversation memory in techtisan is **client-side**. Each client (Chainlit web, Maya, Unreal) holds its own turn history and sends it on every `/ask` via the optional `history` field (`List[ChatTurn]` on `AskRequest`). The engine rebuilds a `ChatMemoryBuffer` per request from that history — it keeps **no** per-user state.

**Why:** this preserves the two core architecture rules simultaneously — the engine stays a stateless module singleton (`get_engine()`), and the `/ask` contract stays backward-compatible (Maya/Unreal that omit `history` get the original one-shot `query_engine.query()` path). A server-side session store would have broken both.

**How to apply:** never move history into the engine or add a session store. To give a new client memory, replicate the pattern: keep a local history list, send pre-call history (so the current turn isn't duplicated), append user+assistant turns after a successful response, and expose a `reset()`. Engine branches on `history`: empty → one-shot query engine; non-empty → `index.as_chat_engine(chat_mode=config.CHAT_MODE, memory=..., similarity_top_k=...)`. See [[avoid-legacy-files]].
