"""Logging helpers for tool calls."""

import inspect
import json
import os
import sys
from datetime import datetime
from functools import wraps
from typing import Callable, ParamSpec, TypeVar

from config import LOG_FILE


P = ParamSpec("P")
R = TypeVar("R")


def _serialize(value: object) -> str:
    """Serialize a value and redact the configured API key."""
    serialized = json.dumps(value, default=str, ensure_ascii=True)
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        serialized = serialized.replace(api_key, "[REDACTED]")
    return serialized


def _write_log(name: str, arguments: object, result: object) -> None:
    """Append one tool-call record to the log."""
    timestamp = datetime.now().isoformat(timespec="seconds")
    line = (
        f"{timestamp} | tool={name} | args={_serialize(arguments)} "
        f"| result={_serialize(result)}\n"
    )

    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open("a", encoding="utf-8") as log_file:
            log_file.write(line)
    except OSError as error:
        print(f"Warning: could not write tool log: {error}", file=sys.stderr)


def log_tool_call(func: Callable[P, R]) -> Callable[P, R]:
    """Log a tool call and convert unexpected failures to error strings."""
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        arguments: object = {"args": args, "kwargs": kwargs}

        try:
            bound = inspect.signature(func).bind(*args, **kwargs)
            bound.apply_defaults()
            arguments = dict(bound.arguments)
            result = func(*args, **kwargs)
        except Exception as error:
            result = f"Error: {error}"

        _write_log(func.__name__, arguments, result)
        return result

    return wrapper
