from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.settings import settings


def ensure_storage_dirs() -> None:
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    settings.jobs_dir.mkdir(parents=True, exist_ok=True)
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.artifacts_dir.mkdir(parents=True, exist_ok=True)


def save_upload_bytes(content: bytes, filename: str) -> Path:
    ensure_storage_dirs()
    safe_name = f"{uuid4().hex}_{Path(filename).name}"
    out_path = settings.uploads_dir / safe_name
    out_path.write_bytes(content)
    return out_path


def save_job_payload(job_id: str, payload: dict[str, Any]) -> Path:
    ensure_storage_dirs()
    out = settings.jobs_dir / f"{job_id}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def read_job_payload(job_id: str) -> dict[str, Any] | None:
    path = settings.jobs_dir / f"{job_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))

