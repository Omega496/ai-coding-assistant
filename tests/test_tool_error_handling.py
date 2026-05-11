"""Stress-test error handling for scenarios 1-4."""

import subprocess
from unittest.mock import patch

from tools.read_file import read_file
from tools.list_directory import list_directory
from tools.search_codebase import search_codebase
from tools.execute_shell import execute_shell


# --- Scenario 1: Read nonexistent file ---
def test_read_nonexistent_file_returns_error_string():
    result = read_file.invoke({"path": "this_file_does_not_exist.txt"})
    assert "Error" in result
    assert "does not exist" in result
    assert "this_file_does_not_exist.txt" in result


def test_read_binary_file_returns_encoding_error(isolated_cwd):
    bad_file = isolated_cwd / "binary.bin"
    bad_file.write_bytes(b"\x80\x81\x82\xff\xfe")
    result = read_file.invoke({"path": "binary.bin"})
    assert "Error" in result
    assert "binary" in result.lower() or "encoding" in result.lower()


# --- Scenario 2: List nonexistent directory ---
def test_list_nonexistent_directory_returns_error_string():
    result = list_directory.invoke({"path": "/absolutely/nonexistent/dir"})
    assert "Error" in result
    assert "does not exist" in result


def test_list_empty_directory_returns_empty_message(isolated_cwd):
    (isolated_cwd / "empty_dir").mkdir()
    result = list_directory.invoke({"path": "empty_dir"})
    assert "empty" in result.lower()


def test_list_directory_recursive_nesting(isolated_cwd):
    (isolated_cwd / "subdir").mkdir()
    (isolated_cwd / "subdir" / "nested.txt").write_text("content")
    result = list_directory.invoke({"path": "."})
    assert "subdir/" in result
    assert "nested.txt" in result


# --- Scenario 3: Search with no matches ---
def test_search_no_matches_returns_no_matches_found(isolated_cwd):
    (isolated_cwd / "sample.txt").write_text("hello world\n")
    result = search_codebase.invoke({"pattern": "ZZZNOMATCH", "path": "."})
    assert "No matches found" in result


def test_search_nonexistent_path_returns_error():
    result = search_codebase.invoke({"pattern": "foo", "path": "/fake/path"})
    assert "Error" in result
    assert "does not exist" in result


# --- Scenario 4: Run failing command ---
def test_execute_shell_failing_command_captures_stderr(mock_interrupt_approve):
    result = execute_shell.invoke({"command": "python3 nonexistent_script_xyz.py"})
    assert "stderr" in result or "Return code:" in result
    assert "Return code: 0" not in result


def test_execute_shell_timeout_returns_error(mock_interrupt_approve):
    with patch(
        "tools.execute_shell.subprocess.run",
        side_effect=subprocess.TimeoutExpired("cmd", 30),
    ):
        result = execute_shell.invoke({"command": "sleep 60"})
        assert "timed out" in result


def test_execute_shell_oserror_returns_error(mock_interrupt_approve):
    with patch(
        "tools.execute_shell.subprocess.run",
        side_effect=OSError("fork failed"),
    ):
        result = execute_shell.invoke({"command": "ls"})
        assert "Error" in result
        assert "fork failed" in result
