"""Sandboxed file tools."""

from pathlib import Path

from send2trash import send2trash

from logging_utils import log_tool_call
from safety import confirm, resolve_in_workspace


@log_tool_call
def write_file(path: str, content: str) -> str:
    """Write text to a file inside the workspace.

    Args:
        path: Relative path to the file.
        content: Text to write.

    Returns:
        A success message or an ``Error: ...`` string.
    """
    try:
        target = resolve_in_workspace(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Wrote {target.name}"
    except (OSError, ValueError) as error:
        return f"Error: {error}"


@log_tool_call
def read_file(path: str) -> str:
    """Read text from a file inside the workspace.

    Args:
        path: Relative path to the file.

    Returns:
        The file text or an ``Error: ...`` string.
    """
    try:
        target = resolve_in_workspace(path)
        return target.read_text(encoding="utf-8")
    except (OSError, UnicodeError, ValueError) as error:
        return f"Error: {error}"


@log_tool_call
def list_files(directory: str = ".") -> str:
    """List entries in a workspace directory.

    Args:
        directory: Relative directory to list.

    Returns:
        Newline-separated entry names or an ``Error: ...`` string.
    """
    try:
        target = resolve_in_workspace(directory)
        if not target.is_dir():
            return "Error: directory does not exist"

        entries = sorted(entry.name for entry in target.iterdir())
        return "\n".join(entries) if entries else "No files found."
    except (OSError, ValueError) as error:
        return f"Error: {error}"


@log_tool_call
def delete_file(path: str) -> str:
    """Move a file inside the workspace to the recycle bin.

    Args:
        path: Relative path to the file.

    Returns:
        A success, cancellation, or ``Error: ...`` string.
    """
    try:
        target = resolve_in_workspace(path)
        if not target.is_file():
            return "Error: file does not exist"

        if not confirm(f"Move {target.name} to trash?"):
            return "Cancelled by user"

        send2trash(str(target))
        return f"Moved {target.name} to trash"
    except (OSError, ValueError) as error:
        return f"Error: {error}"
