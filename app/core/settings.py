from __future__ import annotations

import os
from pathlib import Path


class Settings:
    def __init__(self) -> None:
        self.base_dir = Path(os.getenv("APP_BASE_DIR", Path.cwd()))
        self.format_path = Path(os.getenv("FORMAT_JSON_PATH", self.base_dir / "format.json"))
        self.storage_dir = Path(os.getenv("INGEST_STORAGE_DIR", self.base_dir / "runtime_storage"))
        self.jobs_dir = self.storage_dir / "jobs"
        self.uploads_dir = self.storage_dir / "uploads"
        self.artifacts_dir = self.storage_dir / "artifacts"
        self.vision_service_url = os.getenv("VISION_SERVICE_URL", "http://vision:9001")
        self.enable_playwright = os.getenv("ENABLE_PLAYWRIGHT", "false").lower() == "true"
        self.job_workers = int(os.getenv("JOB_WORKERS", "2"))
        self.vision_timeout_seconds = int(os.getenv("VISION_TIMEOUT_SECONDS", "120"))


settings = Settings()

