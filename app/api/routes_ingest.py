from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.models.payloads import BatchIngestRequest, LinkIngestRequest
from app.services.media_service import MediaIngestionService
from app.services.reddit_service import RedditIngestionService
from app.services.schema_service import SchemaService
from app.storage.filesystem import save_upload_bytes
from app.workers.job_queue import job_queue

router = APIRouter(prefix="/api/ingest", tags=["ingest"])
reddit_service = RedditIngestionService()
media_service = MediaIngestionService()
schema_service = SchemaService()


def _process_link(reddit_url: str) -> dict[str, Any]:
    extraction = reddit_service.ingest(reddit_url)
    return schema_service.map_and_validate(extraction)


def _process_image_path(path: Path) -> dict[str, Any]:
    extraction = media_service.ingest_image(path)
    return schema_service.map_and_validate(extraction)


def _process_video_path(path: Path, sample_every_seconds: int = 3) -> dict[str, Any]:
    extraction = media_service.ingest_video(path, sample_every_seconds=sample_every_seconds)
    return schema_service.map_and_validate(extraction)


@router.post("/link")
def ingest_link(request: LinkIngestRequest) -> Any:
    if request.async_mode:
        state = job_queue.submit(_process_link, str(request.reddit_url))
        return {"job_id": state.job_id, "status": state.status}
    return _process_link(str(request.reddit_url))


@router.post("/image")
async def ingest_image(
    image_url: str | None = Form(default=None),
    async_mode: bool = Form(default=False),
    file: UploadFile | None = File(default=None),
) -> Any:
    if file is None and image_url is None:
        raise HTTPException(status_code=400, detail="Provide image file or image_url")

    if file:
        raw = await file.read()
        path = save_upload_bytes(raw, file.filename or "upload_image")
    else:
        path = media_service.download_to_uploads(image_url, "image_from_url")

    if async_mode:
        state = job_queue.submit(_process_image_path, path)
        return {"job_id": state.job_id, "status": state.status}
    return _process_image_path(path)


@router.post("/video")
async def ingest_video(
    video_url: str | None = Form(default=None),
    async_mode: bool = Form(default=False),
    sample_every_seconds: int = Form(default=3),
    file: UploadFile | None = File(default=None),
) -> Any:
    if file is None and video_url is None:
        raise HTTPException(status_code=400, detail="Provide video file or video_url")

    if file:
        raw = await file.read()
        path = save_upload_bytes(raw, file.filename or "upload_video")
    else:
        path = media_service.download_to_uploads(video_url, "video_from_url")

    if async_mode:
        state = job_queue.submit(_process_video_path, path, sample_every_seconds)
        return {"job_id": state.job_id, "status": state.status}
    return _process_video_path(path, sample_every_seconds=sample_every_seconds)


def _process_batch(items: list[dict[str, str]]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for item in items:
        item_type = item["type"]
        value = item["value"]
        if item_type == "link":
            output.append(_process_link(value))
        elif item_type == "image":
            path = media_service.download_to_uploads(value, "batch_image")
            output.append(_process_image_path(path))
        elif item_type == "video":
            path = media_service.download_to_uploads(value, "batch_video")
            output.append(_process_video_path(path))
        else:
            raise ValueError(f"Unsupported batch item type: {item_type}")
    return output


@router.post("/batch")
def ingest_batch(request: BatchIngestRequest) -> Any:
    payload_items = [item.model_dump() for item in request.items]
    if request.async_mode:
        state = job_queue.submit(_process_batch, payload_items)
        return {"job_id": state.job_id, "status": state.status}
    return _process_batch(payload_items)

