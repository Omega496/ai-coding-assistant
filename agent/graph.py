from typing import Any

from langchain_core.messages import SystemMessage
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agent.prompts import SYSTEM_PROMPT
from agent.state import MessagesState
from tools.read_file import read_file
from tools.write_file import write_file
from tools.list_directory import list_directory
from tools.execute_shell import execute_shell
from tools.search_codebase import search_codebase

# All tools bound to the LLM and registered with the ToolNode
TOOLS = [read_file, write_file, list_directory, execute_shell, search_codebase]

llm = ChatOllama(model="nemotron-3-super:cloud").bind_tools(TOOLS)


def agent(state: MessagesState) -> dict[str, Any]:
    """Agent node — sends messages to LLM, returns response."""
    messages = state["messages"]
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm.invoke(messages)
    return {"messages": [response]}


tool_node = ToolNode(TOOLS)

# Graph: agent → (tools | END), tools → agent
builder = StateGraph(MessagesState)
builder.add_node("agent", agent)
builder.add_node("tools", tool_node)
builder.set_entry_point("agent")
builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
builder.add_edge("tools", "agent")

graph = builder.compile(checkpointer=MemorySaver())
