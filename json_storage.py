"""High level helpers for persisting case information in JSON files."""

from __future__ import annotations

from typing import Dict, Any

from .config import CASES_JSON, SEEN_CASES_JSON
from .utils import read_json, write_json


def load_cases() -> Dict[str, Any]:
    """Return dictionary of all cases from :data:`CASES_JSON`."""
    return read_json(CASES_JSON, {})


def save_cases(cases: Dict[str, Any]) -> None:
    """Write *cases* dictionary to :data:`CASES_JSON`."""
    write_json(CASES_JSON, cases)


def load_seen_cases() -> Dict[str, Any]:
    """Return dictionary of processed message identifiers."""
    return read_json(SEEN_CASES_JSON, {})


def save_seen_cases(seen: Dict[str, Any]) -> None:
    """Persist *seen* dictionary to :data:`SEEN_CASES_JSON`."""
    write_json(SEEN_CASES_JSON, seen)


def update_case(cases: Dict[str, Any], case_number: int, data: Dict[str, Any]) -> None:
    """Update a single *case_number* entry inside *cases* with *data*.

    Missing case entries are created automatically. The function mutates
    the *cases* dictionary in-place to keep usage explicit in the caller.
    """
    case = cases.setdefault(str(case_number), {})
    case.update(data)
