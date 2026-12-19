"""Tests for sandboxed file tools."""

from pathlib import Path

import pytest

import safety
from tools import files


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Create and activate a temporary workspace."""
    workspace_dir = tmp_path / "workspace"
    workspace_dir.mkdir()
    monkeypatch.setattr(safety, "WORKSPACE_DIR", workspace_dir)
    return workspace_dir


def test_write_and_read_file(workspace: Path) -> None:
    """A file can be written and read inside the workspace."""
    assert files.write_file("notes.txt", "hello") == "Wrote notes.txt"
    assert files.read_file("notes.txt") == "hello"


def test_write_creates_parent_directory(workspace: Path) -> None:
    """Writing a nested file creates missing parent directories."""
    assert files.write_file("folder/notes.txt", "hello") == "Wrote notes.txt"
    assert (workspace / "folder" / "notes.txt").read_text(
        encoding="utf-8"
    ) == "hello"


def test_list_files(workspace: Path) -> None:
    """Listing returns sorted entries from the requested directory."""
    (workspace / "b.txt").write_text("b", encoding="utf-8")
    (workspace / "a.txt").write_text("a", encoding="utf-8")

    assert files.list_files(".") == "a.txt\nb.txt"


def test_list_empty_directory(workspace: Path) -> None:
    """Listing an empty directory has a clear result."""
    assert files.list_files(".") == "No files found."


def test_read_escape_returns_error(workspace: Path) -> None:
    """An escaping path returns an error string."""
    result = files.read_file("../secret.txt")
    assert result.startswith("Error:")


def test_list_missing_directory_returns_error(workspace: Path) -> None:
    """A missing directory returns an error string."""
    result = files.list_files("missing")
    assert result.startswith("Error:")


def test_write_to_directory_returns_error(workspace: Path) -> None:
    """Writing to a directory returns an error string."""
    (workspace / "folder").mkdir()
    result = files.write_file("folder", "content")
    assert result.startswith("Error:")


def test_delete_file_confirmed(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Confirmed deletion sends the file to trash."""
    target = workspace / "hello.txt"
    target.write_text("hello", encoding="utf-8")
    calls: list[str] = []

    monkeypatch.setattr(files, "confirm", lambda _: True)
    monkeypatch.setattr(files, "send2trash", calls.append)

    assert files.delete_file("hello.txt") == "Moved hello.txt to trash"
    assert calls == [str(target)]


def test_delete_file_declined(
    workspace: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Declined deletion leaves the file in place."""
    target = workspace / "hello.txt"
    target.write_text("hello", encoding="utf-8")
    calls: list[str] = []

    monkeypatch.setattr(files, "confirm", lambda _: False)
    monkeypatch.setattr(files, "send2trash", calls.append)

    assert files.delete_file("hello.txt") == "Cancelled by user"
    assert target.exists()
    assert calls == []


def test_delete_missing_file_returns_error(workspace: Path) -> None:
    """Deleting a missing file returns an error string."""
    assert files.delete_file("missing.txt").startswith("Error:")
