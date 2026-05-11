import os

from langchain_core.tools import tool


@tool
def read_file(path: str) -> str:
    """Read and return the full contents of a file.

    Args:
        path: Relative file path to read.
    """
    try:
        full_path = os.path.join(os.getcwd(), path)
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()
        return f"Contents of '{path}':\n{content}"
    except FileNotFoundError:
        return f"Error: could not read '{path}' — file does not exist"
    except UnicodeDecodeError:
        return f"Error: could not read '{path}' — file is binary or uses an unsupported encoding"
    except OSError as e:
        return f"Error: could not read '{path}' — {e}"
