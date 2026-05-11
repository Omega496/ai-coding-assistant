import os
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

from agent.graph import graph

console = Console()


def display_tool_call(tool_name: str, tool_args: dict) -> None:
    args_text = Text()
    for key, val in tool_args.items():
        args_text.append(f"  {key}: ", style="bold")
        args_text.append(f"{val}\n")
    console.print(
        Panel(args_text, title=f"Tool: {tool_name}", border_style="yellow", expand=False)
    )


def display_tool_result(tool_name: str, result: str) -> None:
    console.print(
        Panel(
            Text(result, no_wrap=False),
            title=f"Result: {tool_name}",
            border_style="cyan",
            expand=False,
        )
    )


def display_agent_response(content: str) -> None:
    console.print()
    console.print(
        Panel(Markdown(content), title="Assistant", border_style="green", expand=False)
    )
    console.print()


def handle_interrupt(interrupt_value: str) -> bool:
    console.print()
    console.print(
        Panel(
            Text(interrupt_value, style="bold"),
            title="Confirmation Required",
            border_style="magenta",
            expand=False,
        )
    )
    answer = Prompt.ask("Run this command?", choices=["y", "n"], default="n")
    return answer == "y"


def process_events(events, thread_config: dict) -> None:
    seen_tool_ids: set[str] = set()

    for event in events:
        # Handle interrupt — graph paused for user confirmation
        if "__interrupt__" in event:
            interrupt_obj = event["__interrupt__"][0]
            approved = handle_interrupt(interrupt_obj.value)
            resume_events = graph.stream(
                Command(resume=approved), config=thread_config, stream_mode="values"
            )
            process_events(resume_events, thread_config)
            continue

        messages = event.get("messages", [])
        if not messages:
            continue

        last_msg = messages[-1]

        # Display tool calls from AIMessage
        if isinstance(last_msg, AIMessage) and last_msg.tool_calls:
            for tc in last_msg.tool_calls:
                if tc["id"] not in seen_tool_ids:
                    seen_tool_ids.add(tc["id"])
                    display_tool_call(tc["name"], tc["args"])

        # Display tool results
        if isinstance(last_msg, ToolMessage):
            tool_name = last_msg.name or "unknown"
            display_tool_result(tool_name, last_msg.content)

        # Display final agent response (no tool calls)
        if (
            isinstance(last_msg, AIMessage)
            and not last_msg.tool_calls
            and last_msg.content
        ):
            display_agent_response(last_msg.content)


def main() -> None:
    console.print()
    console.print(
        Panel(
            "[bold]AI Coding Assistant[/bold]\n\n"
            "An intelligent coding assistant powered by LangGraph and Ollama.\n"
            "Type [bold cyan]exit[/bold cyan] or [bold cyan]quit[/bold cyan] to leave.",
            title="Welcome",
            border_style="blue",
            expand=False,
        )
    )
    console.print(f"  Working directory: [bold]{os.getcwd()}[/bold]")
    console.print()

    thread_config = {"configurable": {"thread_id": str(uuid4())}}

    while True:
        try:
            user_input = Prompt.ask("[bold green]>[/bold green]")
        except (EOFError, KeyboardInterrupt):
            console.print("\nGoodbye!")
            break

        if not user_input.strip():
            continue
        if user_input.strip().lower() in ("exit", "quit"):
            console.print("Goodbye!")
            break

        try:
            events = graph.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=thread_config,
                stream_mode="values",
            )
            process_events(events, thread_config)
        except Exception as e:
            console.print(
                Panel(
                    f"[red]{type(e).__name__}:[/red] {e}",
                    title="Error",
                    border_style="red",
                    expand=False,
                )
            )


if __name__ == "__main__":
    main()
