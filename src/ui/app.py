import streamlit as st
import sys
import os
from pathlib import Path

# --- Path Injection Setup ---
# Get the absolute path to the directory containing app.py (the 'ui' folder)
current_dir = Path(__file__).resolve().parent

# Get the path to the parent directory (the 'src' folder)
src_dir = current_dir.parent
print(src_dir)
# Add the 'src' directory to Python's system path
if str(src_dir) not in sys.path:
    sys.path.append(str(src_dir))

# --- Now Python can see agent.py ---
from agent import PipelineRouterAgent

# The rest of your Streamlit code goes here...

# --- Mocking the Agent class locally for instant execution ---
# class MockPipelineRouterAgent:
#     def process_query(self, query: str):
#         q = query.lower()
#         if "naming" in q or "convention" in q or "fbx" in q:
#             return {
#                 "resolved_by": "LlamaIndex",
#                 "answer": "All FBX static mesh exports must use PascalCase and end with `_mesh` (e.g., `HeroCharacter_mesh.fbx`).",
#                 "citations": [{"source_file": "naming_conventions_v2.md", "line_range": "12-18"}]
#             }
#         elif "setup" in q or "unreal" in q or "run" in q:
#             return {
#                 "resolved_by": "LangChain/LangGraph",
#                 "answer": "Your Unreal Engine local workspace has been successfully initialized.",
#                 "execution_steps": ["Located UE_PROJECT_PATH", "Ran workspace init hook", "Verified files"]
#             }
#         else:
#             return {
#                 "resolved_by": "RAGFlow",
#                 "answer": "Extracted rendering quality settings from PDF guide.",
#                 "extracted_data": {"Table": "Settings Table Placeholder"}
#             }


@st.cache_resource
def get_agent():
    return PipelineRouterAgent()


import re
import streamlit as st


def format_inline_citations(text: str, citations: list) -> str:
    """
    Finds numerical markers like [1] or [2] in the LLM answer
    and replaces them with the actual document name inline.
    """
    if not citations:
        return text

    def match_replacer(match):
        # Extract the digit, convert to a zero-based array index (e.g., [1] becomes index 0)
        idx = int(match.group(1)) - 1

        # Ensure the index actually exists in our citations list
        if 0 <= idx < len(citations):
            source_name = citations[idx].get("source_file", "Unknown Guide")
            # Format it nicely using Streamlit's Markdown (gray background code block)
            return f" `[{source_name}]`"

            # If the LLM hallucinated a number out of bounds, leave it alone
        return match.group(0)
    # re.sub looks for the literal pattern: open bracket, digits, close bracket
    return re.sub(r'\[(\d+)\]', match_replacer, text)
# --- UI Layout ---
st.set_page_config(page_title="Pipeline Assistant", layout="wide")
st.title("🎨 Production Pipeline Assistant")
st.caption("Ask questions about pipeline tools, guidelines, or setup procedures.")

# Input layout
user_query = st.text_input("How can I help you with the pipeline today?",
                           placeholder="e.g., What are the naming conventions for FBX exports?")

if st.button("Submit Query", type="primary") and user_query:
    agent = get_agent()

    with st.spinner("Routing query and analyzing documents..."):
        response = agent.process_query(user_query)

    resolved_by = response.get("resolved_by")
    raw_answer = response.get("answer", "")
    citations = response.get("citations", [])

    st.subheader("Assistant Answer")

    # Check if we have citations to process
    if resolved_by == "LlamaIndex" and citations:
        # 1. Swap the numbers for actual file names
        inline_answer = format_inline_citations(raw_answer, citations)

        # 2. Render the text with the inline document names
        # st.markdown(inline_answer)
        st.markdown ("test")
        # (Optional) You can still keep a clean list at the bottom for quick downloading/clicking
        with st.expander("View Referenced Line Numbers"):
            for cite in citations:
                st.caption(f"📄 {cite['source_file']} (Lines: {cite['line_range']})")
    else:
        st.markdown(raw_answer)