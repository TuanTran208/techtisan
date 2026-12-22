import os
import json
from typing import Dict, Any, List
from openai import OpenAI
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.core.node_parser import SentenceWindowNodeParser

from llama_index.core.postprocessor import MetadataReplacementPostProcessor

os.environ["OPENAI_BASE_URL"] = "https://mlaas.virtuosgames.com/proxy/openai/v1"
os.environ["MLASS_API_KEY"] = "_--96zRtD3sNygyP7JhHZCN14tbJ_n10DHot5XLqLhM"

# Initialize your OpenAI client (or any local LLM provider like Ollama/vLLM)
#  = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key-here"))
client = OpenAI(
    base_url=os.environ["OPENAI_BASE_URL"],  # Leave this blank to query OpenAI servers.
    api_key=os.environ["MLASS_API_KEY"],  # Switch to the API key for the server you're targeting.
)
doc_dir = os.path.join(os.path.dirname(__file__), "doc")
persist_dir = os.path.join(os.path.dirname(__file__), "storage")
# ==========================================
# 1. FRAMEWORK ENGINES (IMPLEMENTATIONS)
# ==========================================
import os
from typing import Dict, Any
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    Settings,
    StorageContext,
    load_index_from_storage
)
from llama_index.llms.openai import OpenAI as LlamaOpenAI


class LlamaIndexEngine:
    def __init__(self):
        print("\n[System] Initializing LlamaIndex Engine...")

        # 1. Point LlamaIndex to your Custom LLM Endpoint
        Settings.llm = LlamaOpenAI(
            api_key=os.environ.get("MLASS_API_KEY", "your-custom-api-key-here"),
            api_base=os.environ.get("OPENAI_BASE_URL", "http://your-custom-endpoint/v1"),
            model="gpt-4o-mini"  # Change to your local model name if needed
        )
        # 2. Point LlamaIndex's Embedding Engine to your custom endpoint
        Settings.embed_model = OpenAIEmbedding(
            api_key=os.environ.get("MLASS_API_KEY", "your-custom-api-key-here"),
            api_base=os.environ.get("OPENAI_BASE_URL", "http://your-custom-endpoint/v1"),
            model="text-embedding-3-small"  # Or whatever embedding model you are hosting
        )
        # Note: If your custom endpoint DOES NOT support embeddings,
        # you can add: pip install llama-index-embeddings-huggingface
        # and uncomment the next two lines to run embeddings 100% locally:
        # from llama_index.embeddings.huggingface import HuggingFaceEmbedding
        # Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

        # 2. Define our folder paths (relative to where you run streamlit)
        self.doc_dir = os.path.join(os.path.dirname(__file__), "doc")
        self.persist_dir = os.path.join(os.path.dirname(__file__), "storage")

        # 3. Build or Load the Index
        if not os.path.exists(self.persist_dir):
            print(f"[System] Building new index from {self.doc_dir}. This may take a moment...")
            # Read all files in the doc folder
            documents = SimpleDirectoryReader(self.doc_dir, recursive=True).load_data()
            node_parser = SentenceWindowNodeParser.from_defaults(
                window_size=3,  # LLM reads 3 sentences before/after for context
                window_metadata_key="window",
                original_text_metadata_key="original_sentence"
            )

            # 2. Build index with these sentence nodes
            nodes = node_parser.get_nodes_from_documents(documents)
            # Create the vector database
            self.index = VectorStoreIndex(nodes)
            self.index = VectorStoreIndex.from_documents(documents)


            # Save it to disk so we don't have to rebuild it next time
            self.index.storage_context.persist(persist_dir=self.persist_dir)
            print("[System] Index built and saved to ./storage!")
        else:
            print("[System] Loading existing vector index from disk...")
            storage_context = StorageContext.from_defaults(persist_dir=self.persist_dir)
            self.index = load_index_from_storage(storage_context)

        # 4. Create the query engine (retrieves top 3 most relevant document chunks)
        self.query_engine = self.index.as_query_engine(similarity_top_k=3)

    def handle(self, query: str) -> Dict[str, Any]:
        """Queries the local markdown documents and extracts real citations."""
        print(f"\n⚡ [LlamaIndex] Searching local documentation for: '{query}'")

        # This calls the LLM, passing it the relevant chunks of your markdown files
        response = self.query_engine.query(query)

        # Extract the real file names used by the LLM to form the answer
        real_citations = []
        for node in response.source_nodes:
            # SimpleDirectoryReader automatically tags chunks with their source file name
            file_name = node.metadata.get("file_name", "Unknown File")
            print(f"\nSource (Score: {node.score:.3f}):")
            print(node.node.get_content())
            # Avoid duplicate citation badges for the same file
            if not any(c['source_file'] == file_name for c in real_citations):
                real_citations.append({
                    "source_file": file_name,
                    "line_range": node.node.get_content()  # Placeholder, as exact line mapping is complex
                })

        return {
            "resolved_by": "LlamaIndex (Vector DB)",
            "answer": str(response),
            "citations": real_citations
        }


class LangChainEngine:
    def __init__(self):
        print("[System] Initialized LangChain/LangGraph Tool Execution Engine.")

    def handle(self, query: str) -> Dict[str, Any]:
        """Handles action-oriented queries, workflow scripting, and system tasks."""
        print(f"\n⚡ [Routing to LangChain] Processing action: '{query}'")

        # Simulating a tool execution workflow
        executed_steps = [
            "Parsed query for target environment: 'Unreal Engine'",
            "Located local environment variable: UE_PROJECT_PATH",
            "Triggered workspace initialization hook: 'init_unreal_workspace.py'",
            "Workspace successfully generated at C:/Projects/ArtPipeline/Workspace"
        ]

        return {
            "resolved_by": "LangChain/LangGraph",
            "answer": "Your Unreal Engine local workspace has been successfully initialized.",
            "execution_steps": executed_steps,
            "system_status": "SUCCESS"
        }


class RAGFlowEngine:
    def __init__(self):
        print("[System] Initialized RAGFlow Document Layout Parser API.")

    def handle(self, query: str) -> Dict[str, Any]:
        """Handles layout-heavy queries targeting visual/structural PDF data."""
        print(f"\n⚡ [Routing to RAGFlow API] Querying PDF Document layouts: '{query}'")

        # Simulating extracting information from complex tabular/visual PDF schemas
        simulated_table_extraction = {
            "table_title": "Rendering Pipeline Quality Settings",
            "columns": ["Setting", "Low/Med Target", "High Target"],
            "rows": [
                ["Shadow Maps", "2048x2048", "4096x4096"],
                ["Nanite Limit", "Default (100%)", "Uncapped"],
                ["Virtual Textures", "Enabled", "Enabled + High Cache"]
            ]
        }

        return {
            "resolved_by": "RAGFlow (PDF Visual Engine)",
            "answer": "Extracted the target performance settings table from 'pipeline_rendering_spec_2026.pdf' (Page 4).",
            "extracted_data": simulated_table_extraction
        }


# ==========================================
# 2. THE ROUTER ENGINE (THE CONTROLLER)
# ==========================================

class PipelineRouterAgent:
    def __init__(self):
        # Spin up instances of our dedicated engines
        self.llamaindex = LlamaIndexEngine()
        self.langchain = LangChainEngine()
        self.ragflow = RAGFlowEngine()

    def determine_route(self, query: str) -> str:
        """Uses an LLM classification step to inspect query intent and select the engine."""
        system_prompt = (
            "You are an intelligent routing broker for a 3D animation and game development pipeline.\n"
            "Your task is to classify an artist's query into one of three frameworks based on intent:\n\n"
            "1. 'llamaindex': Use this if the query is asking for specific facts, guidelines, naming conventions, "
            "or policies found in guides where direct source citations are required.\n"
            "2. 'langchain': Use this if the query is action-oriented, asks how to run scripts, setup workspaces, "
            "perform automation tasks, or interface with pipeline software (Maya, Unreal, Blender).\n"
            "3. 'ragflow': Use this if the query asks about complex tables, visual flow diagrams, or deep "
            "structural layouts contained in heavy PDF manuals.\n\n"
            "You MUST respond ONLY with a raw JSON object containing the key 'target_framework' and nothing else. "
            "Example format: {\"target_framework\": \"llamaindex\"}"
        )

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",  # Highly cost-efficient and fast for classification
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Query to route: {query}"}
                ],
                response_format={"type": "json_object"},
                temperature=0.0
            )

            result = json.loads(response.choices[0].message.content)
            return result.get("target_framework", "llamaindex")  # Default fallback
        except Exception as e:
            print(f"[Warning] Routing classification failed ({e}). Falling back to LlamaIndex.")
            return "llamaindex"

    def process_query(self, query: str) -> Dict[str, Any]:
        """Main entrypoint to route and resolve queries."""
        target = self.determine_route(query)

        if target == "llamaindex":
            return self.llamaindex.handle(query)
        elif target == "langchain":
            return self.langchain.handle(query)
        elif target == "ragflow":
            return self.ragflow.handle(query)
        else:
            return self.llamaindex.handle(query)


# ==========================================
# 3. TEST DRIVER
# ==========================================

if __name__ == "__main__":
    agent = PipelineRouterAgent()

    # Define realistic artist scenarios
    test_queries = [
        "Show me the joint naming",
    ]

    for q in test_queries:
        print("\n" + "=" * 60)
        print(f"User Query: {q}")
        print("=" * 60)

        output = agent.process_query(q)
        print("\nResult Data:")
        print(json.dumps(output, indent=2))
