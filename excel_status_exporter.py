"""Export machine-readable JSON cases into an Excel summary."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Any

from openpyxl import Workbook, load_workbook

HEADERS = ["YY-MM", "case_descr", "amount", "case_number", "Статус"]


def export_status(cases: Dict[str, Any], path: Path) -> None:
    """Create or update *path* Excel file with human readable case summary."""
    if path.exists():
        wb = load_workbook(path)
        ws = wb.active
        ws.delete_rows(1, ws.max_row)
    else:
        wb = Workbook()
        ws = wb.active
    ws.append(HEADERS)
    for number, info in cases.items():
        ws.append(
            [
                info.get("YY-MM", ""),
                info.get("case_descr", ""),
                info.get("amount", ""),
                int(number),
                info.get("status", ""),
            ]
        )
    wb.save(path)
