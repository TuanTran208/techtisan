import chainlit as cl
import asyncio

import sys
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
# --- 1. Mocking the Agent (Replace with your actual import) ---
from agent import PipelineRouterAgent
class MockPipelineRouterAgent:
    def process_query(self, query: str):
        # Simulating processing time
        query_lower = query.lower()
        if "naming" in query_lower or "texture" in query_lower:
            return {
                "resolved_by": "LlamaIndex",
                "answer": "All texture and mesh exports must use PascalCase. Please refer to the attached documentation for specific suffixes.",
                "citations": [{"source_file": "naming_conventions_v2.md",
                               "content": "## Texture Naming\nAll textures must use PascalCase.\n\n- Base Color: `AssetName_BaseColor`\n- Normal: `AssetName_Normal`\n- Roughness: `AssetName_Roughness`"}]
            }
        else:
            return {
                "resolved_by": "LangChain/LangGraph",
                "answer": "I have successfully verified and initialized your local Unreal Engine workspace.",
                "execution_steps": ["Located UE_PROJECT_PATH", "Verified Unreal version 5.3",
                                    "Generated local cache folders."]
            }


# --- 2. Solve the "Blank Canvas" with Starters ---
@cl.set_starters
async def set_starters():
    return [
        cl.Starter(
            label="🎨 Texture Naming Rules",
            message="What are the naming conventions for textures?",
        ),
        cl.Starter(
            label="⚙️ Setup Unreal Workspace",
            message="How do I initialize my local Unreal workspace?",
        ),
        cl.Starter(
            label="📝 Export Guidelines",
            message="How do I export static meshes for the renderer?",
        )
    ]


# --- 3. Initialize Agent on Chat Start ---
@cl.on_chat_start
async def on_chat_start():
    # Store the agent in the user's session so it's ready to go
    cl.user_session.set("agent", PipelineRouterAgent())

    # Optional: Send a custom greeting message
    await cl.Message(
        content="👋 **Welcome to Pipeline Buddy!**\n\nI can help you search our documentation or run local workspace setups. Click a starter above or type a question!"
    ).send()


# --- 4. Handle Incoming Artist Questions ---
@cl.on_message
async def on_message(message: cl.Message):
    agent = cl.user_session.get("agent")

    # Create a "Step" - This shows a spinning loader and collapses the technical routing details
    async with cl.Step(name="Pipeline Router") as step:
        step.input = message.content

        # We use asyncio.to_thread so the UI doesn't freeze while the agent thinks
        response = await asyncio.to_thread(agent.process_query, message.content)

        resolved_by = response.get("resolved_by", "Unknown Engine")
        step.output = f"Query successfully resolved by the **{resolved_by}** engine."

    # Extract response data
    answer = response.get("answer", "I couldn't process that request.")
    citations = response.get("citations", [])
    execution_steps = response.get("execution_steps", [])

    ui_elements = []

    # Handle Citations dynamically (Side Panel)
    if citations:
        answer += "\n\n**📖 Referenced Documents:**"
        for cite in citations:
            source_name = cite.get("source_file", "Document")
            content = cite.get("content", "Content unavailable.")

            # This creates a clickable link in the chat that opens the markdown in a side panel!
            text_el = cl.Text(name=source_name, content=content, display="side")
            ui_elements.append(text_el)
            answer += f"\n- {source_name}"

    # Handle Execution Steps dynamically
    if execution_steps:
        answer += "\n\n**⚙️ Execution Log:**"
        log_content = "\n".join([f"✅ {s}" for s in execution_steps])

        # Show the logs directly inline
        log_el = cl.Text(name="Pipeline Log", content=log_content, display="inline")
        ui_elements.append(log_el)

    # Send the final polished message back to the artist
    await cl.Message(
        content=answer,
        elements=ui_elements
    ).send()