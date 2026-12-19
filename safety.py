"""Safety helpers for workspace access and destructive actions."""

from pathlib import Path

from config import WORKSPACE_DIR


def resolve_in_workspace(path: str) -> Path:
    """Resolve *path* and reject anything outside the workspace.

    Args:
        path: A relative or absolute path to resolve.

    Raises:
        ValueError: If the resolved path is outside the workspace.
    """
    workspace = WORKSPACE_DIR.resolve()
    candidate = workspace / path
    resolved = candidate.resolve()

    if not resolved.is_relative_to(workspace):
        raise ValueError("Path is outside the workspace")

    current = workspace
    for part in candidate.relative_to(workspace).parts:
        current /= part
        if current.is_symlink():
            raise ValueError("Symlinks are not allowed")

    return resolved


def confirm(action_description: str) -> bool:
    """Ask the user to confirm an action by typing ``y``."""
    print(action_description)
    return input("Type y to confirm: ").strip().lower() == "y"
