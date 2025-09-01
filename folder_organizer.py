"""Create or update local folders for case files."""

from __future__ import annotations

import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict

FORBIDDEN = r'<>:"/\\|?*'
CONSTANT_TEXT = "XXX"


def _sanitize(name: str) -> str:
    return re.sub(f"[{re.escape(FORBIDDEN)}]", "_", name).strip(" .")


def build_folder_name(case_number: int, date_iso: str, amount: float | None) -> str:
    """Return folder name according to project conventions."""
    yy_mm = datetime.fromisoformat(date_iso).strftime("%y-%m")
    parts = ["Нова", yy_mm, CONSTANT_TEXT]
    if amount is not None:
        amount_part = f"{int(round(amount)):,}".replace(",", ".")
        parts.append(amount_part)
    parts.append(f"№{case_number}")
    parts.append("Хелп")
    return _sanitize(" ".join(parts))


def organize_case_folder(base_dir: Path, case_info: Dict) -> Path:
    """Ensure folder for *case_info* exists and move files into it.

    Parameters
    ----------
    base_dir:
        Root directory for case folders.
    case_info:
        Mapping with keys ``case_number``, ``date`` and optionally ``amount``,
        ``invoice_path`` and ``grant_path``.
    """
    case_number = case_info["case_number"]
    date_iso    = case_info["date"]
    amount      = case_info.get("amount")

    # «Правильное» имя папки
    folder_name = build_folder_name(case_number, date_iso, amount)

    existing_path_str = case_info.get("folder_path")
    if existing_path_str and Path(existing_path_str).exists():
        existing_path = Path(existing_path_str)
        # Переименовываем, если старое имя устарело (например, появилась сумма)
        if existing_path.name != folder_name:
            target_path = base_dir / folder_name
            existing_path.rename(target_path)
            folder_path = target_path
        else:
            folder_path = existing_path
    else:
        # Папки ещё не было – создаём с нужным именем
        folder_path = base_dir / folder_name
        folder_path.mkdir(parents=True, exist_ok=True)

    # Зафиксировать актуальный путь
    case_info["folder_path"] = str(folder_path)



    for key in ("invoice_path", "grant_path"):
        src = case_info.get(key)
        if not src:
            continue

        src_path = Path(src)
        # Если файл уже лежит внутри нужной папки и существует – пропускаем
        if src_path.exists() and src_path.parent == folder_path:
            continue

        if src_path.exists():
            dest = folder_path / src_path.name
            shutil.move(str(src_path), dest)
            case_info[key] = str(dest)

    case_info["folder_path"] = str(folder_path)
    return folder_path
