"""Generate a Word letter to the bank and save it into the case folder."""

from __future__ import annotations

from pathlib import Path
from datetime import datetime, timedelta

from docx import Document                       # pip install python-docx

# ── настройки ───────────────────────────────────────────────────────────
THRESHOLD_USD = 5_000
TEMPLATES = {
    "small": Path(__file__).parent / "data" / "Письмо на Банк Благотворит.docx",
    "large": Path(__file__).parent / "data" / "Письмо на Банк шаблон.docx",
}

# ── локальные утилиты ───────────────────────────────────────────────────
_MONTHS_UA = (
    "січня", "лютого", "березня", "квітня", "травня", "червня",
    "липня", "серпня", "вересня", "жовтня", "листопада", "грудня",
)

def _ua_date(d: datetime) -> str:
    """31 серпня 2025 р."""
    return f"{d.day} {_MONTHS_UA[d.month-1]} {d.year} р."

def _with_groups(n: float) -> str:
    """12 500 → 12 500 (узкие пробелы между группами по 3 цифры)."""
    return f"{n:,.0f}".replace(",", "\u202F")

def _replace_all(doc: Document, mapping: dict[str, str]) -> None:
    """Грубая замена плейсхолдеров и в параграфах, и в таблицах."""
    containers = [doc.paragraphs]                     # абзацы уровня документа
    for table in doc.tables:                          # абзацы внутри всех ячеек
        for row in table.rows:
            containers.extend(cell.paragraphs for cell in row.cells)

    for container in containers:
        for p in container:
            if not p.text:
                continue
            new = p.text
            for k, v in mapping.items():
                new = new.replace(k, v)
            if new != p.text:
                p.text = new


# ── основной интерфейс ──────────────────────────────────────────────────
def generate(info: dict, case_num: int, case_dir: Path) -> Path:
    """
    Создаёт письмо в банк и возвращает Path к сохранённому DOCX.

    Требуются ключи:
        info["amount_float"]  – сумма счёта в USD (float или str)
        info["date_inv"]      – дата Invoice 'YYYY-MM-DD'
    """
    amount = float(info["amount_float"])
    inv_date = datetime.strptime(info["date_inv"], "%Y-%m-%d")

    small = amount < THRESHOLD_USD
    tpl_path = TEMPLATES["small" if small else "large"]
    doc = Document(tpl_path)

    mapping = {
        "{{CASE_NUM}}": str(case_num),
        "{{FULL_AMOUNT}}": _with_groups(amount),
        "{{DATE}}": _ua_date(inv_date),
        "{{DATE+1}}": _ua_date(inv_date + timedelta(days=1)),
        "{{DATE+2}}": _ua_date(inv_date + timedelta(days=2)),
        "{{DATE+3}}": _ua_date(inv_date + timedelta(days=3)),
        "{{DATE_MM_ONLY}}": f"{inv_date.month:02d}",
    }
    _replace_all(doc, mapping)

    out_name = (
        f"Лист_в_банк_{case_num}.docx" if small
        else f"Письмо_в_банк_№{case_num}.docx"
    )
    out_path = case_dir / out_name
    doc.save(out_path)
    return out_path
