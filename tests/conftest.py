import pytest
from unittest.mock import patch


@pytest.fixture(autouse=True)
def isolated_cwd(tmp_path, monkeypatch):
    """Change working directory to tmp_path for every test.

    All tools resolve paths via os.getcwd(), so this isolates
    test file operations from the real project directory.
    """
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def mock_interrupt_approve():
    """Mock langgraph interrupt() to return True (user approves)."""
    with patch("tools.execute_shell.interrupt", return_value=True) as mock:
        yield mock


@pytest.fixture
def mock_interrupt_decline():
    """Mock langgraph interrupt() to return False (user declines)."""
    with patch("tools.execute_shell.interrupt", return_value=False) as mock:
        yield mock
