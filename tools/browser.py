"""Browser tools for opening URLs and search pages."""

import webbrowser
from urllib.parse import urlencode, urlparse

from logging_utils import log_tool_call


@log_tool_call
def open_url(url: str) -> str:
    """Open an HTTP or HTTPS URL in the default browser.

    Args:
        url: A URL or host name. Missing schemes use HTTPS.

    Returns:
        A success message or an ``Error: ...`` string.
    """
    try:
        candidate = url.strip()
        parsed = urlparse(candidate)

        if not parsed.scheme:
            candidate = f"https://{candidate}"
            parsed = urlparse(candidate)

        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return "Error: only http and https URLs are allowed"

        if not webbrowser.open(candidate):
            return "Error: browser did not open the URL"

        return f"Opened {candidate}"
    except (OSError, webbrowser.Error, ValueError) as error:
        return f"Error: {error}"


@log_tool_call
def web_search(query: str) -> str:
    """Open a Google search results page for *query*.

    Args:
        query: Text to search for.

    Returns:
        A success message or an ``Error: ...`` string.
    """
    search_url = f"https://www.google.com/search?{urlencode({'q': query})}"
    return open_url(search_url)
