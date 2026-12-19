"""Tests for tool-call logging."""

from pathlib import Path

import pytest

import logging_utils


def test_log_tool_call_records_and_redacts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Tool arguments and results are logged without the API key."""
    log_file = tmp_path / "agent.log"
    monkeypatch.setattr(logging_utils, "LOG_FILE", log_file)
    monkeypatch.setenv("GEMINI_API_KEY", "secret-api-key")

    @logging_utils.log_tool_call
    def sample(value: str) -> str:
        return f"received {value}"

    assert sample("secret-api-key") == "received secret-api-key"
    log_text = log_file.read_text(encoding="utf-8")
    assert "tool=sample" in log_text
    assert "args=" in log_text
    assert "result=" in log_text
    assert "secret-api-key" not in log_text
    assert "[REDACTED]" in log_text


def test_log_tool_call_contains_exceptions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unexpected tool exceptions become error strings."""
    log_file = tmp_path / "agent.log"
    monkeypatch.setattr(logging_utils, "LOG_FILE", log_file)

    @logging_utils.log_tool_call
    def fail() -> str:
        raise RuntimeError("boom")

    assert fail() == "Error: boom"
    assert "Error: boom" in log_file.read_text(encoding="utf-8")


def test_log_tool_call_contains_invalid_arguments(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Malformed tool arguments become error strings."""
    log_file = tmp_path / "agent.log"
    monkeypatch.setattr(logging_utils, "LOG_FILE", log_file)

    @logging_utils.log_tool_call
    def sample(value: str) -> str:
        return value

    assert sample().startswith("Error:")
    assert "Error:" in log_file.read_text(encoding="utf-8")
