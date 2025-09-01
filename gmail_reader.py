"""Utilities for reading Gmail and extracting new case numbers."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Dict, List

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from zoneinfo import ZoneInfo

from .config import BASE_DIR
from .utils import append_log

from .config import SCOPES

SUBJECT_RE = re.compile(r"for Approved case\s+(\d{8})", re.I)
TZ = ZoneInfo("Europe/Kyiv")


def get_service() -> any:
    """Return an authorised Gmail API service instance."""
    token_file = BASE_DIR / "token.json"
    creds: Credentials | None = None
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file))
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(BASE_DIR / "client_secret.json"), SCOPES
        )
        creds = flow.run_local_server(port=0)
        token_file.write_text(creds.to_json(), encoding="utf-8")
    return build("gmail", "v1", credentials=creds, cache_discovery=False)


def extract_case_number(subject: str) -> int | None:
    """Extract 8-digit case number from e-mail subject."""
    if m := SUBJECT_RE.search(subject):
        return int(m.group(1))
    return None


def fetch_new_cases(service, seen: Dict[str, dict], log: List[str]) -> List[Dict]:
    """Fetch new case notifications from Gmail.

    Parameters
    ----------
    service:
        Gmail API service instance.
    seen:
        Mapping of already processed message identifiers.
    log:
        List to append debug messages to.
    """
    after = (datetime.now(TZ) - timedelta(days=10)).strftime("%Y/%m/%d")
    query = (
        "from:docusign.net "
        "subject:Завершен OR subject:Завершён "
        f"after:{after}"
    )
    result = service.users().messages().list(userId="me", q=query).execute()
    messages = []
    for msg in result.get("messages", []):
        msg_id = msg["id"]
        if msg_id in seen:
            continue
        meta = service.users().messages().get(
            userId="me", id=msg_id, format="metadata", metadataHeaders=["Subject", "Date"]
        ).execute()
        headers = {h["name"]: h["value"] for h in meta["payload"]["headers"]}
        case_number = extract_case_number(headers.get("Subject", ""))
        if not case_number:
            append_log(log, f"⚠️  Не смог извлечь номер из темы: {headers.get('Subject','')}")
            continue
        date = parsedate_to_datetime(headers.get("Date", ""))
        messages.append({
            "msg_id": msg_id,
            "case_number": case_number,
            "date": date.date().isoformat(),
        })
    return messages
