"""Tests for browser tools."""

import pytest

from tools import browser


def test_open_url_adds_https(monkeypatch: pytest.MonkeyPatch) -> None:
    """A host name is opened with HTTPS."""
    opened: list[str] = []
    monkeypatch.setattr(
        browser.webbrowser,
        "open",
        lambda url: opened.append(url) or True,
    )

    assert browser.open_url("github") == "Opened https://github"
    assert opened == ["https://github"]


def test_open_url_accepts_https(monkeypatch: pytest.MonkeyPatch) -> None:
    """A valid HTTPS URL is opened unchanged."""
    opened: list[str] = []
    monkeypatch.setattr(
        browser.webbrowser,
        "open",
        lambda url: opened.append(url) or True,
    )

    assert browser.open_url("https://github.com") == "Opened https://github.com"
    assert opened == ["https://github.com"]


def test_open_url_rejects_other_scheme(monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-http scheme is rejected."""
    opened: list[str] = []
    monkeypatch.setattr(browser.webbrowser, "open", opened.append)

    result = browser.open_url("ftp://example.com")
    assert result.startswith("Error:")
    assert opened == []


def test_open_url_handles_browser_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    """A browser that reports failure returns an error string."""
    monkeypatch.setattr(browser.webbrowser, "open", lambda _: False)
    assert browser.open_url("github").startswith("Error:")


def test_web_search_encodes_query(monkeypatch: pytest.MonkeyPatch) -> None:
    """The search query is URL encoded before opening."""
    opened: list[str] = []
    monkeypatch.setattr(
        browser.webbrowser,
        "open",
        lambda url: opened.append(url) or True,
    )

    result = browser.web_search("python tutorials")
    assert result.startswith("Opened ")
    assert opened == [
        "https://www.google.com/search?q=python+tutorials"
    ]
