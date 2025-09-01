"""Entry point orchestrating the *mega_case_tool* workflow."""

from __future__ import annotations

from pathlib import Path
from datetime import datetime
import sys        # читаем номер кейса из CLI


# ── Логи ────────────────────────────────────────────────────────────────
LOG_DIR = Path(__file__).parent / "data"     # папка data
LOG_DIR.mkdir(exist_ok=True)                # создаём, если нет
LOG_FILE = LOG_DIR / "mega_case_tool.log"   # основной лог
MAX_LOG_SIZE = 1_048_576                    # 1 МБ для ротации

# ── Чтение номера кейса из командной строки ───────────────────────────
def get_cli_case() -> str | None:
    """Возвращает номер кейса, переданный первым аргументом CLI, либо None."""
    return sys.argv[1] if len(sys.argv) > 1 else None

def prepend_log(file_path: Path, session_lines: list[str]) -> None:
    """Записывает текущую сессию в начало файла; если станет > 1 МБ — архивирует."""
    header = f"=== {datetime.now():%Y-%m-%d %H:%M} ==="
    session_text = "\n".join([header, *session_lines, ""])  # пустая строка-разделитель

    old_text = file_path.read_text(encoding="utf-8") if file_path.exists() else ""

    # — Ротация ---------------------------------------------------------
    future_size = len(session_text.encode("utf-8")) + len(old_text.encode("utf-8"))
    if future_size > MAX_LOG_SIZE and file_path.exists():
        archive_name = file_path.with_name(f"mega_case_tool_{datetime.now():%Y%m%d}.log")
        file_path.rename(archive_name)
        old_text = ""  # начинаем новый «чистый» лог

    file_path.write_text(session_text + old_text, encoding="utf-8")

from typing import Dict

from googleapiclient.discovery import build

from . import (
    gmail_reader,
    drive_downloader,
    invoice_parser,
    folder_organizer,
    google_sheet_writer,
    json_storage,
    excel_status_exporter,
    telegram_reporter,
)
from .config import CASES_ROOT, CASE_STATUS_XLSX
from .utils import append_log
from . import bank_letter_generator

  

def run() -> None:
    """Execute the full processing pipeline."""
    log: list[str] = []
    cases: Dict[str, Dict] = json_storage.load_cases()
    seen = json_storage.load_seen_cases()
    
    manual_case = get_cli_case()
    if manual_case:
        # если кейс ещё не записан – добавляем заглушку
        if manual_case not in cases:
            cases[manual_case] = {
                "status": "Ожидает Invoice",
                "date": datetime.now().strftime("%Y-%m-%d"),
            }
        append_log(log, f"▶️ Ручной режим, кейс {manual_case}")
    else:
        gmail_service = gmail_reader.get_service()
        new_msgs = gmail_reader.fetch_new_cases(gmail_service, seen, log)
        for msg in new_msgs:
            number = msg["case_number"]
            json_storage.update_case(
                cases,
                number,
                {"status": "Ожидает Invoice", "date": msg["date"]},
            )
            seen[msg["msg_id"]] = {}
            append_log(log, f"📬 Найдено письмо по новому кейсу №{number}")
    drive_service = drive_downloader.get_service()
    sheets_service = build("sheets", "v4", credentials=drive_service._http.credentials)

    for number_str, info in cases.items():
        if manual_case and number_str != manual_case:
            continue     
        if info.get("status") in ("Готово"):
            # if info.get("status") in ("Готово, "Деньги отправлены""): =======
            continue
        number = int(number_str)
        try:
            files = drive_downloader.download_case_files(drive_service, number, CASES_ROOT)
            info.update({k: str(v) for k, v in files.items()})
            for key, path in files.items():
                append_log(log, f"📥 скачан файл {Path(path).name}")
            if "invoice_path" in files:
                parsed = invoice_parser.parse_invoice(Path(files["invoice_path"]))
                invoice_dt = parsed.get("date")      # YYYY-MM-DD из Invoice
                parsed.pop("date", None)             # не затирать дату письма
                info["date_inv"] = invoice_dt        # понадобится для письма
                info.update(parsed)                  # добавляем сумму и др.
                info["YY-MM"] = info["date"][:7][2:]  # берём год-месяц из письма
                # ➕ добавляем описание кейса в лог, если оно найдено
                if info.get("case_descr"):
                    append_log(
                        log,
                        f"📝 Описание кейса №{number}: {info['case_descr']}"
                    )
                append_log(log, f"📊 Invoice №{number} распарсен")

            case_dir = folder_organizer.organize_case_folder(
                CASES_ROOT, {**info, "case_number": number}
            )
            append_log(log, f"📂 Папка кейса №{number} сформирована")

            # ── Письмо в банк (папка уже на месте) ───────
            # ── Письмо в банк ────────────────────────────
            letter_path = bank_letter_generator.generate(info, number, case_dir)

            append_log(log, f"📝 Письмо в банк сгенерировано → {letter_path.name}")

            google_sheet_writer.upsert_case(sheets_service, {**info, "case_number": number})
            append_log(log, f"📊 Добавлено в таблицу запись по кейсу №{number}")
            info["status"] = "Деньги отправлены"
            append_log(log, "")
        except Exception as e:  # noqa: BLE001 - broad for workflow
            info["status"] = f"Ошибка: {e}".strip()
            append_log(log, f"❌ Ошибка для кейса №{number}: {e}")
            append_log(log, "")

    json_storage.save_cases(cases)
    json_storage.save_seen_cases(seen)
    excel_status_exporter.export_status(cases, CASE_STATUS_XLSX)
    telegram_reporter.send_report(log)
    prepend_log(LOG_FILE, log)



if __name__ == "__main__":
    run()
