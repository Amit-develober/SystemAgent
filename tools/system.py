"""Safe tools for opening workspace files and allowlisted apps."""

import os
import subprocess
from pathlib import Path

from logging_utils import log_tool_call
from safety import resolve_in_workspace


ALLOWED_APPS: dict[str, list[str]] = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "paint": ["mspaint.exe"],
}

BLOCKED_FILE_SUFFIXES = {
    ".bat",
    ".cmd",
    ".com",
    ".exe",
    ".hta",
    ".js",
    ".jse",
    ".lnk",
    ".msi",
    ".pif",
    ".ps1",
    ".scr",
    ".vbs",
}


@log_tool_call
def open_target(target: str) -> str:
    """Open a workspace file or an allowlisted app name.

    Allowed app names are ``notepad``, ``calculator``, and ``paint``.

    Args:
        target: A workspace file path or allowlisted app name.

    Returns:
        A success message or an ``Error: ...`` string.
    """
    resolved: Path | None = None
    try:
        resolved = resolve_in_workspace(target)
    except ValueError:
        pass

    if resolved is not None and resolved.is_file():
        if resolved.suffix.lower() in BLOCKED_FILE_SUFFIXES:
            return "Error: not allowed"
        try:
            return _open_file(resolved)
        except (OSError, ValueError) as error:
            return f"Error: {error}"

    app_arguments = ALLOWED_APPS.get(target.strip().lower())
    if app_arguments is None:
        return "Error: not allowed"

    try:
        subprocess.Popen(app_arguments)
        return f"Opened {target}"
    except OSError as error:
        return f"Error: {error}"


def _open_file(path: Path) -> str:
    """Open a workspace file with the operating system default app."""
    if os.name == "nt":
        os.startfile(str(path))
    elif os.name == "posix":
        command = "open" if os.uname().sysname == "Darwin" else "xdg-open"
        subprocess.Popen([command, str(path)])
    else:
        return "Error: unsupported operating system"

    return f"Opened {path.name}"
