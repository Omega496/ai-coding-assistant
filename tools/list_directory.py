import os

from langchain_core.tools import tool

IGNORED_DIRS = {"__pycache__", ".git", "node_modules", ".venv", ".mypy_cache", ".pytest_cache", ".ruff_cache"}
IGNORED_EXTENSIONS = {".pyc"}


def _should_skip(name: str) -> bool:
    """Return True if the entry should be excluded from directory listings."""
    if name in IGNORED_DIRS:
        return True
    if any(name.endswith(ext) for ext in IGNORED_EXTENSIONS):
        return True
    return False


def _list_recursive(path: str, prefix: str, depth: int, max_depth: int) -> str:
    """Recursively list directory contents up to max_depth levels."""
    if depth > max_depth:
        return ""
    try:
        entries = sorted(os.listdir(path))
    except OSError:
        return ""
    lines = []
    dirs = [e for e in entries if os.path.isdir(os.path.join(path, e)) and not _should_skip(e)]
    files = [e for e in entries if os.path.isfile(os.path.join(path, e)) and not _should_skip(e)]
    for name in dirs:
        lines.append(f"{prefix}{name}/")
        child = os.path.join(path, name)
        lines.append(_list_recursive(child, prefix + "  ", depth + 1, max_depth))
    for name in files:
        lines.append(f"{prefix}{name}")
    return "\n".join(line for line in lines if line)


@tool
def list_directory(path: str = ".") -> str:
    """List all files and directories at the given path, recursively up to 2 levels deep.

    Args:
        path: Relative path to list. Defaults to current directory.
    """
    try:
        full_path = os.path.join(os.getcwd(), path)
        if not os.path.isdir(full_path):
            return f"Error: could not list '{path}' — directory does not exist"
        output = _list_recursive(full_path, "", 0, 2)
        if not output:
            return f"Directory '{path}' is empty"
        return f"Contents of '{path}':\n{output}"
    except OSError as e:
        return f"Error: could not list '{path}' — {e}"
