from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict

from .normalizer import (
    detect_language,
    extract_entities,
    extract_post_id,
    extract_sub_platform,
)


def _nullify_template(template: Any) -> Any:
    if isinstance(template, dict):
        return {k: _nullify_template(v) for k, v in template.items()}
    if isinstance(template, list):
        return []
    return None


def _to_canonical_post_url(canonical_url: str, permalink: Any) -> str:
    if isinstance(permalink, str) and permalink:
        return f"https://www.reddit.com{permalink}".rstrip("/")
    return canonical_url.rstrip("/")


class SchemaMapper:
    def __init__(self, schema_template: Dict[str, Any]):
        self.schema_template = deepcopy(schema_template)

    def empty_record(self) -> Dict[str, Any]:
        return _nullify_template(self.schema_template)

    def map_record(
        self,
        canonical_url: str,
        extracted: Dict[str, Any],
        ocr_text: str | None = None,
    ) -> Dict[str, Any]:
        record = self.empty_record()
        text_for_language = f"{extracted.get('title') or ''}\n{extracted.get('body') or ''}".strip()
        if not text_for_language and ocr_text:
            text_for_language = ocr_text

        dish_names, restaurant_names, location_mentions = extract_entities(
            extracted.get("title"),
            extracted.get("body"),
        )

        post_id = extracted.get("post_id") or extract_post_id(canonical_url)
        post_body = extracted.get("body")
        if (not post_body) and ocr_text:
            post_body = ocr_text

        record["post_id"] = f"reddit_{post_id}" if post_id else None
        record["source"]["platform"] = "reddit"
        record["source"]["post_url"] = _to_canonical_post_url(canonical_url, extracted.get("permalink"))
        record["source"]["sub_platform"] = extract_sub_platform(extracted.get("subreddit"))

        record["post_metadata"]["author_name"] = extracted.get("author")
        record["post_metadata"]["author_id"] = extracted.get("author_id")
        record["post_metadata"]["post_title"] = extracted.get("title")
        record["post_metadata"]["post_text"] = post_body
        record["post_metadata"]["language"] = detect_language(text_for_language)
        record["post_metadata"]["created_at"] = extracted.get("created_at")
        record["post_metadata"]["engagement"]["upvotes"] = extracted.get("upvotes")
        record["post_metadata"]["engagement"]["downvotes"] = extracted.get("downvotes")
        record["post_metadata"]["engagement"]["comments_count"] = extracted.get("comments_count")
        record["post_metadata"]["engagement"]["shares"] = None

        record["media"]["image_urls"] = extracted.get("media", {}).get("image_urls", [])
        record["media"]["video_urls"] = extracted.get("media", {}).get("video_urls", [])

        record["location_data"]["location_text"] = location_mentions[0] if location_mentions else None
        record["location_data"]["geo_tag"] = None

        record["hashtags"] = []
        record["mentioned_entities_raw"]["dish_names"] = dish_names
        record["mentioned_entities_raw"]["restaurant_names"] = restaurant_names
        record["mentioned_entities_raw"]["location_mentions"] = location_mentions
        record["comments"] = extracted.get("comments", [])
        return record

