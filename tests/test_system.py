"""Tests for safe target opening."""

from pathlib import Path

import pytest

import safety
from tools import system


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Create and activate a temporary workspace."""
    workspace_dir = tmp_path / "workspace"
    workspace_dir.mkdir()
    monkeypatch.setattr(safety, "WORKSPACE_DIR", workspace_dir)
    return workspace_dir


def test_open_workspace_file(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A workspace file opens with the OS default app."""
    target = workspace / "hello.txt"
    target.write_text("hello", encoding="utf-8")
    opened: list[str] = []
    monkeypatch.setattr(system.os, "startfile", opened.append)

    assert system.open_target("hello.txt") == "Opened hello.txt"
    assert opened == [str(target)]


def test_open_allowlisted_app(monkeypatch: pytest.MonkeyPatch) -> None:
    """An allowlisted app starts with a list of arguments."""
    calls: list[list[str]] = []

    def fake_popen(arguments: list[str]) -> None:
        calls.append(arguments)

    monkeypatch.setattr(system.subprocess, "Popen", fake_popen)

    assert system.open_target("notepad") == "Opened notepad"
    assert calls == [["notepad.exe"]]


def test_open_disallowed_target(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unknown app or outside path is rejected."""
    calls: list[list[str]] = []
    monkeypatch.setattr(system.subprocess, "Popen", calls.append)

    assert system.open_target("unknown") == "Error: not allowed"
    assert calls == []


def test_open_executable_file_is_not_allowed(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Executable files cannot be opened by the OS default app."""
    target = workspace / "malware.exe"
    target.write_text("not really executable", encoding="utf-8")
    opened: list[str] = []
    monkeypatch.setattr(system.os, "startfile", opened.append)

    assert system.open_target("malware.exe") == "Error: not allowed"
    assert opened == []


def test_open_absolute_escape_is_not_allowed(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An absolute path outside the workspace is not allowed."""
    outside = workspace.parent / "outside.txt"
    calls: list[list[str]] = []
    monkeypatch.setattr(system.subprocess, "Popen", calls.append)

    assert system.open_target(str(outside)) == "Error: not allowed"
    assert calls == []
