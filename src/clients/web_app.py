"""Streamlit thin client for techtisan.

Calls the central FastAPI service over HTTP — it does **not** import the engine or
any heavy libs. This is the phase-1 replacement for ``src/ui/app.py``.

Run with::

    uv run streamlit run src/clients/web_app.py
"""
import os
import re
import sys
from pathlib import Path

import requests
import streamlit as st

# Reuse the shared config for the API URL (config-driven, no magic constants).
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
try:
    from src.core.config import config

    API_URL = config.API_URL
except Exception:  # pragma: no cover - fallback if run outside the repo layout
    API_URL = os.environ.get("TECHTISAN_API_URL", "http://localhost:8000")

REQUEST_TIMEOUT = 120


def format_inline_citations(text: str, citations: list) -> str:
    """Replace numeric markers like ``[1]`` in the answer with the source file name."""
    if not citations:
        return text

    def match_replacer(match):
        idx = int(match.group(1)) - 1
        if 0 <= idx < len(citations):
            source_name = citations[idx].get("source_file", "Unknown Guide")
            return f" `[{source_name}]`"
        return match.group(0)

    return re.sub(r"\[(\d+)\]", match_replacer, text)


def call_api(path: str, payload: dict) -> dict:
    """POST to the techtisan service and return the parsed JSON response."""
    resp = requests.post(f"{API_URL}{path}", json=payload, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def render_answer(response: dict) -> None:
    """Render an answer + its real citations."""
    answer = response.get("answer", "")
    citations = response.get("citations", [])

    st.subheader("Assistant Answer")
    # Gate on real data (presence of citations), not a brittle engine-name string.
    if citations:
        st.markdown(format_inline_citations(answer, citations))
        with st.expander("View sources"):
            for cite in citations:
                st.caption(f"📄 **{cite.get('source_file', 'Unknown')}**")
                snippet = cite.get("snippet")
                if snippet:
                    st.caption(f"> {snippet}")
    else:
        st.markdown(answer)


# --- UI Layout ---
st.set_page_config(page_title="Pipeline Assistant", layout="wide")
st.title("🎨 Production Pipeline Assistant")
st.caption("Ask questions about pipeline tools, guidelines, or setup procedures.")
st.caption(f"Service: {API_URL}")

tab_ask, tab_summarize, tab_checklist = st.tabs(["Ask", "Summarize", "Checklist"])

with tab_ask:
    user_query = st.text_input(
        "How can I help you with the pipeline today?",
        placeholder="e.g., What are the naming conventions for FBX exports?",
    )
    if st.button("Submit Query", type="primary", key="ask_btn") and user_query:
        with st.spinner("Querying documentation..."):
            try:
                render_answer(call_api("/ask", {"query": user_query}))
            except requests.RequestException as exc:
                st.error(f"Could not reach the service at {API_URL}: {exc}")

with tab_summarize:
    doc = st.text_input(
        "Document to summarize (or 'all')",
        value="all",
        placeholder="e.g., anim-rigging-rules.md",
    )
    if st.button("Summarize", type="primary", key="sum_btn"):
        with st.spinner("Summarizing..."):
            try:
                render_answer(call_api("/summarize", {"doc": doc or "all"}))
            except requests.RequestException as exc:
                st.error(f"Could not reach the service at {API_URL}: {exc}")

with tab_checklist:
    task = st.text_input(
        "What are you about to do?",
        placeholder="e.g., publish a scene",
    )
    if st.button("Build checklist", type="primary", key="chk_btn") and task:
        with st.spinner("Building checklist..."):
            try:
                render_answer(call_api("/checklist", {"task": task}))
            except requests.RequestException as exc:
                st.error(f"Could not reach the service at {API_URL}: {exc}")
