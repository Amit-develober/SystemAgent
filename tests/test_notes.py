"""Tests for the note-taking tool."""

from datetime import datetime
from pathlib import Path

import pytest

import safety
from tools import notes


class FrozenDatetime:
    """Fixed datetime used for deterministic test output."""

    @classmethod
    def now(cls) -> datetime:
        """Return a fixed local datetime."""
        return datetime(2026, 1, 2, 3, 4, 5)


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Create and activate a temporary workspace."""
    workspace_dir = tmp_path / "workspace"
    workspace_dir.mkdir()
    monkeypatch.setattr(safety, "WORKSPACE_DIR", workspace_dir)
    monkeypatch.setattr(notes, "datetime", FrozenDatetime)
    return workspace_dir


def test_take_note_appends_timestamped_entry(workspace: Path) -> None:
    """A note is appended with a timestamp and title."""
    assert notes.take_note("buy milk", "Shopping") == "Added note to notes.md"

    content = (workspace / "notes.md").read_text(encoding="utf-8")
    assert content == (
        "[2026-01-02T03:04:05] Shopping\nbuy milk\n\n"
    )


def test_take_note_appends_multiple_entries(workspace: Path) -> None:
    """Multiple notes remain in the same file."""
    notes.take_note("first")
    notes.take_note("second")

    content = (workspace / "notes.md").read_text(encoding="utf-8")
    assert content.count("[2026-01-02T03:04:05] Note") == 2
    assert "first" in content
    assert "second" in content
