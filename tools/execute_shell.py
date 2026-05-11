import subprocess

from langchain_core.tools import tool
from langgraph.types import interrupt


@tool
def execute_shell(command: str) -> str:
    """Execute a shell command after user confirmation.

    Args:
        command: The shell command to execute.
    """
    try:
        # Pause graph, surface command to user for approval
        approved = interrupt(f"Execute shell command: {command}?")
        if not approved:
            return f"Command declined by user: {command}"

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )

        parts = [f"Command: {command}"]
        if result.stdout:
            parts.append(f"stdout:\n{result.stdout}")
        if result.stderr:
            parts.append(f"stderr:\n{result.stderr}")
        parts.append(f"Return code: {result.returncode}")
        return "\n".join(parts)

    except subprocess.TimeoutExpired:
        return f"Error: command timed out after 30 seconds — {command}"
    except OSError as e:
        return f"Error: could not execute command — {e}"
