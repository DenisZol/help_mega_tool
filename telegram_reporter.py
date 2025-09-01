"""Send aggregated log messages to Telegram."""

from __future__ import annotations

from typing import Iterable

import requests

from .config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

API_URL = "https://api.telegram.org/bot{token}/sendMessage"


def send_report(messages: Iterable[str]) -> None:
    """Send *messages* joined into a single Telegram notification."""
    text = "\n".join(messages)
    if not text.strip():
        return
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "parse_mode": "Markdown",
        "text": text,
    }
    requests.post(API_URL.format(token=TELEGRAM_TOKEN), data=payload, timeout=10)
