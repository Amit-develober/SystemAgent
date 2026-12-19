"""Tests for workspace and confirmation safety helpers."""

from pathlib import Path

import pytest

import safety


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Create and activate a temporary workspace."""
    workspace_dir = tmp_path / "workspace"
    workspace_dir.mkdir()
    monkeypatch.setattr(safety, "WORKSPACE_DIR", workspace_dir)
    return workspace_dir


def test_resolves_relative_path(workspace: Path) -> None:
    """A path inside the workspace resolves to its absolute location."""
    assert safety.resolve_in_workspace("notes.txt") == workspace / "notes.txt"


def test_rejects_parent_escape(workspace: Path) -> None:
    """Parent traversal cannot escape the workspace."""
    with pytest.raises(ValueError):
        safety.resolve_in_workspace("../secret.txt")


def test_rejects_absolute_escape(workspace: Path, tmp_path: Path) -> None:
    """An absolute path outside the workspace is rejected."""
    with pytest.raises(ValueError):
        safety.resolve_in_workspace(str(tmp_path / "secret.txt"))


def test_rejects_symlink_escape(workspace: Path, tmp_path: Path) -> None:
    """A symlink that points outside the workspace is rejected."""
    outside = tmp_path / "outside.txt"
    outside.write_text("secret", encoding="utf-8")
    link = workspace / "link.txt"

    try:
        link.symlink_to(outside)
    except OSError as error:
        pytest.skip(f"Symlink creation is unavailable: {error}")

    with pytest.raises(ValueError):
        safety.resolve_in_workspace("link.txt")


def test_rejects_internal_symlink(workspace: Path) -> None:
    """A symlink to a file inside the workspace is rejected."""
    target = workspace / "target.txt"
    target.write_text("target", encoding="utf-8")
    link = workspace / "link.txt"

    try:
        link.symlink_to(target)
    except OSError as error:
        pytest.skip(f"Symlink creation is unavailable: {error}")

    with pytest.raises(ValueError):
        safety.resolve_in_workspace("link.txt")


def test_confirm_accepts_y(monkeypatch: pytest.MonkeyPatch) -> None:
    """Typing y confirms the action."""
    monkeypatch.setattr("builtins.input", lambda _: "y")
    assert safety.confirm("Delete this file?") is True


def test_confirm_rejects_other_input(monkeypatch: pytest.MonkeyPatch) -> None:
    """Any input other than y declines the action."""
    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert safety.confirm("Delete this file?") is False
