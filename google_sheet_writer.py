"""Write case information into Google Sheets."""

from __future__ import annotations

from typing import Dict, List

from googleapiclient.discovery import build

from .config import SHEET_ID  # placeholder
SHEET_RANGE = "Help Global!A:L"


def upsert_case(service, case_info: Dict) -> None:
    """Insert or update a row in the Google Sheet for *case_info*.

    The case number acts as a unique key. Existing rows are updated, otherwise a
    new row is appended. Only a very small subset of fields is handled here to
    keep the function focused and pure.
    """
    values = service.spreadsheets().values().get(
        spreadsheetId=SHEET_ID, range=SHEET_RANGE
    ).execute().get("values", [])

    case_number = str(case_info["case_number"])
    row_data = [
        case_info.get("date", ""),
        "",
        "",
        case_number,
        case_info.get("case_descr", ""),
        case_info.get("amount", ""),
    ]
    for idx, row in enumerate(values, start=1):
        if len(row) > 3 and row[3] == case_number:
            rng = f"Help Global!A{idx}:F{idx}"
            service.spreadsheets().values().update(
                spreadsheetId=SHEET_ID,
                range=rng,
                valueInputOption="USER_ENTERED",
                body={"values": [row_data]},
            ).execute()
            return

    service.spreadsheets().values().append(
        spreadsheetId=SHEET_ID,
        range=SHEET_RANGE,
        valueInputOption="USER_ENTERED",
        insertDataOption="INSERT_ROWS",
        body={"values": [row_data]},
    ).execute()
