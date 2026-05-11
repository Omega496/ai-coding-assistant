# AI Coding Assistant

A local-first CLI coding agent that reads, writes, searches, and executes code in your project — powered by LangGraph and Ollama, with zero cloud dependencies.

## Demo

![Demo](demo.gif)

## What It Does

This is a terminal-based coding assistant that operates directly in your project directory. You describe what you want in natural language — "find all TODO comments," "refactor this function," "run the tests" — and the agent uses a set of focused tools to read your codebase, make changes, search for patterns, and execute shell commands. It runs entirely on your machine through Ollama, so your code never leaves your local environment.

The agent follows a ReAct (Reason + Act) loop: it receives your request, decides which tool to call, observes the result, and either calls another tool or responds with a summary. This continues until the task is done. For destructive operations like shell commands, the agent pauses and asks for your explicit approval before executing — no surprises.

The CLI is built with Rich for clean, readable output. Tool calls and results appear in styled panels so you can see exactly what the agent is doing at each step. The conversation maintains context across turns within a session, so follow-up questions work naturally.

## Architecture

```
 User Input
     |
     v
+----------+
| Rich CLI |  (main.py — input loop, styled output)
+----------+
     |
     v
+------------------+
| LangGraph ReAct  |  (agent/graph.py)
|                  |
|  +-----------+   |
|  | Agent Node|---+---> LLM (Ollama / nemotron-3-super)
|  +-----------+   |
|        |         |
|   tools_condition|
|        |         |
|  +-----------+   |
|  | Tool Node |---+---> read_file, write_file, list_directory,
|  +-----------+   |     search_codebase, execute_shell
|        |         |
|        +---------+  (loop until no more tool calls)
+------------------+
     |
     v
+----------+
| Rich CLI |  (styled panels: tool calls, results, response)
+----------+
```

**ReAct loop:** The agent node sends the conversation to the LLM. If the LLM returns tool calls, the graph routes to the Tool Node, executes them, and feeds results back to the agent. This repeats until the LLM produces a final text response with no tool calls.

**Shell confirmation:** The `execute_shell` tool uses LangGraph's `interrupt()` to pause the graph before running any command. The CLI displays the command in a panel and prompts you to approve or decline. The graph resumes with `Command(resume=True)` or `Command(resume=False)`. Approved commands execute; declined ones return a message without running anything.

## Features

- **5 focused tools** — read files, write files, list directories, search codebase (ripgrep with Python fallback), execute shell commands
- **Human-in-the-loop shell execution** — every shell command requires explicit user confirmation before running
- **Local-first** — runs entirely on your machine via Ollama, no API keys or cloud services
- **Rich CLI** — styled panels for tool calls, tool results, agent responses, and error messages
- **Session memory** — conversation context persists across turns within a single session via LangGraph's in-memory checkpointer
- **CWD-scoped** — all file operations resolve relative to your current working directory, agent cannot escape the project root
- **Error-resilient** — every tool wraps operations in try/except and returns descriptive error strings instead of crashing the graph
- **Codebase search** — ripgrep-powered search with automatic Python fallback if `rg` is not installed

## Tech Stack

| Technology | Purpose |
|---|---|
| **LangGraph** | Agent orchestration — ReAct loop, tool routing, interrupt/resume |
| **LangChain Core** | Tool decorator, message types, LLM interface |
| **Ollama** | Local LLM inference (nemotron-3-super:cloud) |
| **Rich** | Terminal UI — panels, markdown rendering, styled prompts |
| **ripgrep** | Fast codebase search (with Python fallback) |
| **uv** | Package management and script execution |
| **pytest** | Test suite with isolated fixtures |

## Installation

**Prerequisites:** Python 3.13+, [Ollama](https://ollama.com/) installed and running.

```bash
# Pull the model
ollama pull nemotron-3-super:cloud

# Clone the repo
git clone https://github.com/yourusername/ai-coding-assistant.git
cd ai-coding-assistant

# Install dependencies
uv sync

# Run the assistant
uv run assistant
```

## Usage

**Ask it to explore your codebase:**

```
> What files are in the src directory?
```

The agent calls `list_directory`, reads the tree, and summarizes the structure.

**Search for patterns:**

```
> Find all places where we call the database connection
```

The agent calls `search_codebase` with the pattern and reports matches with file paths and line numbers.

**Edit files:**

```
> Add type hints to the calculate_total function in billing.py
```

The agent reads the file, identifies the function, rewrites it with type hints, and confirms the changes.

**Run commands (with confirmation):**

```
> Run the test suite
```

The agent proposes `pytest` in a confirmation panel. You approve, it runs, and the agent reports pass/fail results.

## Project Structure

```
ai-coding-assistant/
├── main.py                    # Entry point — Rich CLI loop, event processing, interrupt handling
├── agent/
│   ├── __init__.py
│   ├── graph.py               # LangGraph ReAct graph — nodes, edges, LLM binding
│   ├── state.py               # MessagesState type alias
│   └── prompts.py             # System prompt with agent rules
├── tools/
│   ├── __init__.py
│   ├── read_file.py           # Read file contents relative to CWD
│   ├── write_file.py          # Create or overwrite files, auto-creates directories
│   ├── list_directory.py      # Recursive directory listing (2 levels deep)
│   ├── execute_shell.py       # Shell execution with interrupt() confirmation
│   └── search_codebase.py     # Ripgrep search with Python fallback
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # Shared fixtures — isolated CWD, interrupt mocks
│   ├── test_tool_error_handling.py   # Error scenarios across all tools
│   └── test_execute_shell_decline.py # Interrupt approve/decline tests
├── pyproject.toml             # Project config, dependencies, entry point
└── uv.lock                   # Locked dependency versions
```
