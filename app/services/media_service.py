from __future__ import annotations

from pathlib import Path
from typing import Any, Dict
from urllib.parse import urlparse

import httpx

from app.models.extraction import NormalizedExtraction
from app.services.vision_client import VisionClient
from app.storage.filesystem import save_upload_bytes


def _guess_filename_from_url(url: str, fallback: str) -> str:
    parsed = urlparse(url)
    name = Path(parsed.path).name
    if name:
        return name
    return fallback


class MediaIngestionService:
    def __init__(self) -> None:
        self.vision = VisionClient()

    def download_to_uploads(self, media_url: str, fallback_name: str) -> Path:
        response = httpx.get(media_url, timeout=60)
        response.raise_for_status()
        filename = _guess_filename_from_url(media_url, fallback_name)
        return save_upload_bytes(response.content, filename)

    def ingest_image(self, image_path: Path) -> NormalizedExtraction:
        extracted = self.vision.extract_image(image_path)
        return _vision_to_normalized(extracted, canonical_url=None)

    def ingest_video(self, video_path: Path, sample_every_seconds: int = 3) -> NormalizedExtraction:
        extracted = self.vision.extract_video(video_path, sample_every_seconds=sample_every_seconds)
        return _vision_to_normalized(extracted, canonical_url=None)


def _vision_to_normalized(payload: Dict[str, Any], canonical_url: str | None) -> NormalizedExtraction:
    return NormalizedExtraction(
        post_id=payload.get("post_id"),
        subreddit=payload.get("subreddit"),
        title=payload.get("title"),
        body=payload.get("body"),
        author=payload.get("author"),
        author_id=payload.get("author_id"),
        created_at=payload.get("created_at"),
        upvotes=payload.get("upvotes"),
        downvotes=payload.get("downvotes"),
        comments_count=payload.get("comments_count"),
        permalink=payload.get("permalink"),
        media=payload.get("media", {"image_urls": [], "video_urls": []}),
        comments=payload.get("comments", []),
        canonical_url=canonical_url,
        platform=payload.get("platform", "reddit"),
        entities=payload.get(
            "entities",
            {"dish_names": [], "restaurant_names": [], "location_mentions": []},
        ),
    )

