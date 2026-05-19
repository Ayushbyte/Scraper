from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, HttpUrl


class LinkIngestRequest(BaseModel):
    reddit_url: HttpUrl
    async_mode: bool = False


class ImageIngestRequest(BaseModel):
    image_url: Optional[HttpUrl] = None
    async_mode: bool = False


class VideoIngestRequest(BaseModel):
    video_url: Optional[HttpUrl] = None
    async_mode: bool = False
    sample_every_seconds: int = Field(default=3, ge=1, le=30)


class BatchItem(BaseModel):
    type: Literal["link", "image", "video"]
    value: str


class BatchIngestRequest(BaseModel):
    items: list[BatchItem]
    async_mode: bool = True


class JobResponse(BaseModel):
    job_id: str
    status: str
    result: Optional[Any] = None
    error: Optional[str] = None

