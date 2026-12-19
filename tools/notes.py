"""Workspace note-taking tool."""

from datetime import datetime

from logging_utils import log_tool_call
from safety import resolve_in_workspace


@log_tool_call
def take_note(text: str, title: str = "") -> str:
    """Append a timestamped note to workspace/notes.md.

    Args:
        text: The note text.
        title: Optional note title.

    Returns:
        A success message or an ``Error: ...`` string.
    """
    try:
        target = resolve_in_workspace("notes.md")
        timestamp = datetime.now().isoformat(timespec="seconds")
        heading = title.strip() or "Note"
        entry = f"[{timestamp}] {heading}\n{text.rstrip()}\n\n"

        with target.open("a", encoding="utf-8") as note_file:
            note_file.write(entry)

        return "Added note to notes.md"
    except (OSError, ValueError) as error:
        return f"Error: {error}"
