"""Configuration constants for the *mega_case_tool* package.

This module centralises paths and tokens used across the project so that
other modules can remain completely decoupled from the runtime environment.
All paths are represented with :class:`pathlib.Path` objects to ensure
cross-platform behaviour.
"""

from __future__ import annotations

from pathlib import Path

# Base directory for the project
BASE_DIR: Path = Path(__file__).resolve().parent

# Data files
DATA_DIR: Path = BASE_DIR / "data"
CASES_JSON: Path = DATA_DIR / "cases.json"
SEEN_CASES_JSON: Path = DATA_DIR / "seen_cases.json"
CASE_STATUS_XLSX: Path = DATA_DIR / "cases_status.xlsx"

# Абсолютный корень, где лежат все кейс-папки
CASES_ROOT = Path(r"F:\Служебная\Волонтерство 4UA\_Гранты\_ХЕЛП ГЛОБАЛ КЕЙСЫ")

# External helper scripts
FUNCTIONS_DIR: Path = Path(r"F:\\Служебная\\Волонтерство 4UA\\ChatGPT\\Автоматизация\\Functions")

# --- OAuth scopes (единый список для всех модулей) --------------------------
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/spreadsheets",        # ← добавили Sheets
]

# Telegram settings (placeholders – provide real values in production)
TELEGRAM_TOKEN: str = "8192866756:AAGK6qkPYsYzpi7VVimkgFT_C0Go4d7cPB0"
TELEGRAM_CHAT_ID: int = 394545729

# --- Google Drive
# ID корневой папки Help Global
GOOGLE_ROOT_FOLDER_ID = "1KNvnzuBL_froKQs-JVd8TVoGDMtL4-wx"

# --- Google Sheet
SHEET_ID = "1Pr0rb89ZIsy2qiBkZAySPuEf9B_zdn58CDurhtnQm0U"

__all__ = [
    "BASE_DIR",
    "DATA_DIR",
    "CASES_JSON",
    "SEEN_CASES_JSON",
    "CASE_STATUS_XLSX",
    "FUNCTIONS_DIR",
    "TELEGRAM_TOKEN",
    "TELEGRAM_CHAT_ID",
    "GOOGLE_ROOT_FOLDER_ID",
    "SHEET_ID",
    "SCOPES",
    "CASES_ROOT",
]
