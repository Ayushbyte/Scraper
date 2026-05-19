from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class NormalizedExtraction(BaseModel):
    post_id: Optional[str] = None
    subreddit: Optional[str] = None
    title: Optional[str] = None
    body: Optional[str] = None
    author: Optional[str] = None
    author_id: Optional[str] = None
    created_at: Optional[str] = None
    upvotes: Optional[int] = None
    downvotes: Optional[int] = None
    comments_count: Optional[int] = None
    permalink: Optional[str] = None
    media: Dict[str, List[str]] = Field(default_factory=lambda: {"image_urls": [], "video_urls": []})
    comments: List[Dict[str, Any]] = Field(default_factory=list)
    platform: str = "reddit"
    canonical_url: Optional[str] = None
    entities: Dict[str, List[str]] = Field(
        default_factory=lambda: {
            "dish_names": [],
            "restaurant_names": [],
            "location_mentions": [],
        }
    )

