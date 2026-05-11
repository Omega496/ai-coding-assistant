import os

from langchain_core.tools import tool


@tool
def write_file(path: str, content: str) -> str:
    """Create or overwrite a file with the given content.

    Creates intermediate directories if they don't exist.

    Args:
        path: Relative file path to write.
        content: Content to write to the file.
    """
    try:
        full_path = os.path.join(os.getcwd(), path)
        dirname = os.path.dirname(full_path)
        if dirname:
            os.makedirs(dirname, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        line_count = content.count("\n") + 1 if content else 0
        return f"Wrote {line_count} line(s) to '{path}'"
    except OSError as e:
        return f"Error: could not write '{path}' — {e}"
