from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import httpx

from app.core.settings import settings


class VisionClient:
    def __init__(self) -> None:
        self.base_url = settings.vision_service_url.rstrip("/")
        self.timeout = settings.vision_timeout_seconds

    def extract_image(self, image_path: Path) -> Dict[str, Any]:
        with image_path.open("rb") as f:
            files = {"file": (image_path.name, f, "application/octet-stream")}
            response = httpx.post(
                f"{self.base_url}/vision/image/extract",
                files=files,
                timeout=self.timeout,
            )
        response.raise_for_status()
        return response.json()

    def extract_video(self, video_path: Path, sample_every_seconds: int = 3) -> Dict[str, Any]:
        with video_path.open("rb") as f:
            files = {"file": (video_path.name, f, "application/octet-stream")}
            response = httpx.post(
                f"{self.base_url}/vision/video/extract",
                files=files,
                data={"sample_every_seconds": str(sample_every_seconds)},
                timeout=self.timeout,
            )
        response.raise_for_status()
        return response.json()

