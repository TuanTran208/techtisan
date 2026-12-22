import os
import sys
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from prompt_toolkit import PromptSession
from prompt_toolkit.history import InMemoryHistory


# Import your existing backend logic
sys.path.append(os.path.abspath("src"))
from agent import PipelineRouterAgent

# --- Mocking the Agent for this demo ---
class MockPipelineRouterAgent:
    def process_query(self, query: str):
        import time;
        time.sleep(1.5)  # Simulate LLM thinking
        return {
            "resolved_by": "LlamaIndex",
            "answer": "To export FBX correctly, ensure you use `PascalCase` and end the filename with `_mesh`.\n\n```python\n# Example hook\ndef check_name(name):\n    return name.endswith('_mesh')\n```",
            "citations": [{"source_file": "naming_conventions_v2.md", "line_range": "12-18"}]
        }


def main():
    console = Console()
    agent = PipelineRouterAgent()  # Replace with your real agent
    session = PromptSession(history=InMemoryHistory())

    # Clear terminal and show a welcome banner
    os.system('cls' if os.name == 'nt' else 'clear')
    console.print(Panel(
        "[bold cyan]Pipeline Agent CLI v1.0[/bold cyan]\nType [bold yellow]/exit[/bold yellow] to quit or [bold yellow]/clear[/bold yellow] to reset.",
        expand=False))

    while True:
        try:
            # 1. Get user input with prompt_toolkit (supports arrow-key history!)
            user_input = session.prompt("❯ ")

            if not user_input.strip():
                continue
            if user_input.lower() in ['/exit', '/quit']:
                console.print("[dim]Shutting down agent...[/dim]")
                break
            if user_input.lower() in ['/clear', '/c']:
                os.system('cls' if os.name == 'nt' else 'clear')
                continue

            # 2. Show the "Thinking" spinner
            with console.status("[bold green]Agent routing and analyzing documents...", spinner="dots"):
                response = agent.process_query(user_input)

            # 3. Format and Render the Output
            resolved_by = response.get("resolved_by", "Unknown")
            raw_answer = response.get("answer", "")

            # Print Engine Metadata
            console.print(f"\n[dim italic]⚡ Routed via {resolved_by}[/dim italic]")

            # Print the Markdown Answer
            console.print(Markdown(raw_answer))

            # Print Citations / Logs if they exist
            if "citations" in response:
                console.print("\n[bold]📖 Citations:[/bold]")
                for cite in response["citations"]:
                    console.print(f"  [cyan]• {cite['source_file']}[/cyan] [dim](Lines: {cite['line_range']})[/dim]")

            console.print("\n" + "─" * 50 + "\n")  # Divider

        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            console.print("\n[dim]Use /exit to quit.[/dim]")
            continue
        except EOFError:
            # Handle Ctrl+D gracefully
            break


if __name__ == "__main__":
    main()