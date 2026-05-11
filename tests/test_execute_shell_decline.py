"""Scenario 5: Decline execute_shell confirmation.

Tests that declining the interrupt prevents command execution,
and approving allows it.
"""

from tools.execute_shell import execute_shell


def test_decline_does_not_execute_command(mock_interrupt_decline, isolated_cwd):
    sentinel = isolated_cwd / "sentinel.txt"
    result = execute_shell.invoke({"command": f"touch {sentinel}"})
    assert not sentinel.exists(), "Bug: command ran despite user declining"
    assert "declined" in result.lower()


def test_approve_executes_command(mock_interrupt_approve, isolated_cwd):
    test_file = isolated_cwd / "test_output.txt"
    result = execute_shell.invoke({"command": f"echo approved > {test_file}"})
    assert test_file.exists()
    assert "Return code: 0" in result
