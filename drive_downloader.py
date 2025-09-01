"""Download required documents from Google Drive case folders."""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Dict, Optional

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from .config import BASE_DIR

from .config import SCOPES

from .config import GOOGLE_ROOT_FOLDER_ID as ROOT_FOLDER_ID   # placeholder
FORBIDDEN = r'<>:"/\\|?*'


def get_service() -> any:
    """Authorise and return Google Drive API service."""
    token = BASE_DIR / "token.json"
    creds: Credentials | None = None
    if token.exists():
        creds = Credentials.from_authorized_user_file(str(token))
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
        token.write_text(creds.to_json(), encoding="utf-8")
    return build("drive", "v3", credentials=creds)


def _clean_name(name: str) -> str:
    return re.sub(f"[{re.escape(FORBIDDEN)}]", "_", name).strip(" .")


def find_case_folder(service, case_number: int) -> Optional[str]:
    """Return folder id for a case number or ``None`` if missing."""
    name = f"{case_number:08d}"
    query = (
        f"'{ROOT_FOLDER_ID}' in parents and "
        "mimeType='application/vnd.google-apps.folder' and "
        f"name='{name}' and trashed=false"
    )
    resp = service.files().list(
        q=query,
        fields="files(id)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
        corpora="allDrives",
        pageSize=1,
    ).execute()
    files = resp.get("files", [])
    return files[0]["id"] if files else None


def _find_latest_pdf(service, parent_id: str, prefix: str) -> Optional[Dict]:
    resp = service.files().list(
        q=f"'{parent_id}' in parents and mimeType='application/pdf' and trashed=false",
        orderBy="modifiedTime desc",
        fields="files(id, name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
        corpora="allDrives",
        pageSize=100,
    ).execute()
    for f in resp.get("files", []):
        if prefix.lower() in f["name"].lower():
            return f
    return None


def _download_pdf(service, file_meta: Dict, dest_name: str, target_dir: Path) -> Path:
    dest_name = _clean_name(dest_name)
    if not dest_name.lower().endswith(".pdf"):
        dest_name += ".pdf"
    dest = target_dir / dest_name
    request = service.files().get_media(fileId=file_meta["id"])
    with io.FileIO(dest, "wb") as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return dest


def download_case_files(service, case_number: int, target_dir: Path) -> Dict[str, Path]:
    """Download Invoice and Grant Agreement for *case_number*.

    Returns a mapping ``{"invoice_path": Path, "grant_path": Path}`` with
    items present only when successfully downloaded.
    """
    folder_id = find_case_folder(service, case_number)
    if not folder_id:
        return {}
    target_dir.mkdir(parents=True, exist_ok=True)
    result: Dict[str, Path] = {}
    if meta := _find_latest_pdf(service, folder_id, "Invoice"):
        result["invoice_path"] = _download_pdf(
            service, meta, f"Invoice {case_number}.pdf", target_dir
        )
    if meta := _find_latest_pdf(service, folder_id, "Agreement"):
        result["grant_path"] = _download_pdf(
            service, meta,
            f"Agreement {case_number}.pdf",
            target_dir
        )
    return result
