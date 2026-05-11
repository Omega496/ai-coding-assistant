# CLAUDE.md — AI Coding Assistant Project

## Project Overview
Python CLI coding assistant. User cd into project dir, run tool, ask it read/write/edit/search/execute code.

## Tech Stack
- **LLM**: nemotron-3-super:cloud via Ollama (local)
- **Agent Framework**: LangGraph (single ReAct agent loop)
- **CLI**: Rich library (colored output, panels, spinners)
- **Package Manager**: uv
- **Config**: pyproject.toml (no requirements.txt)
- **Search**: ripgrep via Python subprocess
- **Python Version**: 3.11+

## Final Project Structure
```
ai-coding-assistant/
├── main.py                  # Entry point — CLI setup with Rich, launches graph
├── agent/
│   ├── __init__.py
│   ├── graph.py             # LangGraph ReAct graph definition
│   ├── state.py             # MessagesState definition
│   └── prompts.py           # System prompt
├── tools/
│   ├── __init__.py
│   ├── read_file.py
│   ├── write_file.py
│   ├── list_directory.py
│   ├── execute_shell.py     # Uses LangGraph interrupt() for confirmation
│   └── search_codebase.py   # ripgrep-based
├── pyproject.toml
└── README.md
```

## Architecture Decisions (Non-Negotiable)
- **Single ReAct agent loop** — no multi-agent. One graph, one agent node, tool nodes.
- **CWD-based scoping** — agent operates from `os.getcwd()`. All paths resolved relative to CWD.
- **In-memory MessagesState** — no cross-session persistence. LangGraph built-in state only.
- **LangGraph `interrupt()`** — only for execute_shell confirmation. Never plain `input()` in tool logic.
- **Error handling** — every tool try/except, returns descriptive error string. Never raise into graph.
- **No web search tool** — out of scope.

## The 5 Tools
| Tool | File | Description |
|---|---|---|
| `read_file` | tools/read_file.py | Read any file relative to CWD |
| `write_file` | tools/write_file.py | Create or overwrite file relative to CWD |
| `list_directory` | tools/list_directory.py | List files/dirs relative to CWD |
| `execute_shell` | tools/execute_shell.py | Run shell cmd — use LangGraph interrupt() before executing |
| `search_codebase` | tools/search_codebase.py | Search files via ripgrep subprocess |

## System Prompt Rules (in agent/prompts.py)
1. Role: expert coding assistant in project dir
2. Always read file before editing
3. Never assume file contents
4. Minimize tool calls — no repeats
5. Concise — act more than explain
6. Brief summary after task done
7. CWD = project root — never leave it

## Rich CLI Behavior (in main.py)
- Spinner while agent thinking
- Colored panels: tool calls (name + args), tool results
- Clear separator between user turns
- Agent response in distinct styled panel
- execute_shell: display command before interrupt confirmation

## Code Style Rules
- Type hints on all functions
- All tools same interface pattern (LangGraph tool decorator)
- No logic in main.py — bootstrap + run only
- graph.py clean — graph wiring only, no business logic
- Each tool file self-contained, independently testable

## graphify

Knowledge graph at graphify-out/.

Rules:
- Before architecture questions, read graphify-out/GRAPH_REPORT.md for god nodes + community structure
- If graphify-out/wiki/index.md exists, navigate instead of raw files
- For cross-module relations, prefer `graphify query "<question>"`, `graphify path "<A>" "<B>"`, `graphify explain "<concept>"` over grep — traverses EXTRACTED + INFERRED edges
- After code changes, run `graphify update .` to refresh graph (AST-only, no API cost)


## pyproject.toml Must Include
```toml
[project]
name = "ai-coding-assistant"
version = "0.1.0"
requires-python = ">=3.11"

[project.scripts]
assistant = "main:main"

[tool.uv]
dev-dependencies = []
```

## Key Dependencies
- `langgraph`
- `langchain-ollama`
- `langchain-core`
- `rich`

## What to Build First (Day 1 Priority)
Simplest end-to-end skeleton first: Ollama → LangGraph ReAct loop → Rich CLI → one dummy tool. Then add real tools one by one.

## README Must Include
1. Demo GIF or screenshot at top
2. One-paragraph description
3. Architecture diagram (ASCII or image)
4. Features list
5. Install steps via `uv`
6. Usage instructions
7. Tech stack section