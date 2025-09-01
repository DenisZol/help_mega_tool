"""Utility helpers for :mod:`mega_case_tool`.

The functions defined here are intentionally small and side-effect free.
They provide basic operations reused across multiple modules.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable, List


def read_json(path: Path, default: Any) -> Any:
    """Return JSON contents of *path* or ``default`` if file is missing.

    Parameters
    ----------
    path:
        File path to read.
    default:
        Value returned when the file does not exist.
    """
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return default


def write_json(path: Path, data: Any) -> None:
    """Serialize *data* to *path* in UTF‑8 JSON format."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def append_log(log: List[str], message: str) -> None:
    """Append *message* to *log* list and print it.

    The function is tiny but keeps printing centralised in a single place so it
    can be mocked during tests.
    """
    log.append(message)
    print(message)
