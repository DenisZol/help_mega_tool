"""
invoice_parser.py  — обёртка над внешним parser_Invoicev2.

* динамически подгружает  FUNCTIONS_DIR / "parser_Invoicev2.py"
* всегда добавляет ключ  amount_float  в возвращаемом словаре
"""

from __future__ import annotations

from importlib import util as _import_util
from pathlib import Path
from typing import Dict

from .config import FUNCTIONS_DIR

# ── 1. подключаем внешний модуль ------------------------------------------------
_PARSER_PATH = FUNCTIONS_DIR / "parser_Invoicev2.py"
_PARSER_SPEC = _import_util.spec_from_file_location("parser_Invoicev2", _PARSER_PATH)
if not (_PARSER_SPEC and _PARSER_SPEC.loader):
    raise ImportError(f"External parser not found: {_PARSER_PATH}")

_PARSER_MODULE = _import_util.module_from_spec(_PARSER_SPEC)
_PARSER_SPEC.loader.exec_module(_PARSER_MODULE)  # type: ignore[attr-defined]


# ── 2. публичная функция --------------------------------------------------------
def parse_invoice(path: Path) -> Dict:
    """
    Разобрать PDF-Invoice и вернуть словарь полей *parsed*.

    После вызова внешнего парсера гарантирует наличие
    parsed["amount_float"] (если удалось извлечь сумму).
    """
    parsed: Dict = _PARSER_MODULE.parse_invoice(str(path))  # type: ignore[attr-defined]

    # ── normalize amount_float ───────────────────────────────────────────────
    if "amount_float" not in parsed:
        if "amount_int" in parsed:
            parsed["amount_float"] = float(parsed["amount_int"])

        elif "amount_full" in parsed:
            import re

            # вытаскиваем только цифры, точки и запятые
            raw = re.sub(r"[^\d.,]", "", parsed["amount_full"])
            normal = raw.replace("\u202F", "").replace(" ", "").replace(",", ".")
            try:
                parsed["amount_float"] = float(normal)
            except ValueError:
                # сумма всё ещё в странном формате – оставляем без amount_float
                pass


    return parsed
