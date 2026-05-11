import os
import shutil
import subprocess

from langchain_core.tools import tool


def _python_fallback(pattern: str, search_path: str) -> str:
    """Pure Python grep fallback when ripgrep is not installed."""
    results = []
    for root, dirs, files in os.walk(search_path):
        dirs[:] = [d for d in dirs if d not in {"__pycache__", ".git", "node_modules", ".venv"}]
        for name in files:
            filepath = os.path.join(root, name)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    for i, line in enumerate(f, 1):
                        if pattern in line:
                            rel = os.path.relpath(filepath, os.getcwd())
                            results.append(f"{rel}:{i}:{line.rstrip()}")
            except (UnicodeDecodeError, OSError):
                continue
    return "\n".join(results)


@tool
def search_codebase(pattern: str, path: str = ".") -> str:
    """Search for a pattern in files using ripgrep. Falls back to Python if rg is not installed.

    Args:
        pattern: The text pattern to search for.
        path: Relative directory path to search in. Defaults to current directory.
    """
    try:
        full_path = os.path.join(os.getcwd(), path)
        if not os.path.isdir(full_path):
            return f"Error: could not search '{path}' — directory does not exist"

        if shutil.which("rg"):
            result = subprocess.run(
                ["rg", "--line-number", "--with-filename", pattern, full_path],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                return result.stdout
            if result.returncode == 1:
                return f"No matches found for pattern: {pattern}"
            return f"Error: ripgrep failed — {result.stderr.strip()}"
        else:
            output = _python_fallback(pattern, full_path)
            if not output:
                return f"No matches found for pattern: {pattern}"
            return output
    except subprocess.TimeoutExpired:
        return f"Error: search timed out for pattern '{pattern}'"
    except OSError as e:
        return f"Error: could not search '{path}' — {e}"
