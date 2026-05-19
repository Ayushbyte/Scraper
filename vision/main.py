from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Dict, List

from fastapi import FastAPI, File, Form, UploadFile

from vision.backends.granite_hf import GraniteHFBackend
from vision.config import vision_config
from vision.prompts.image_prompts import combined_image_prompt
from vision.prompts.video_prompts import combined_video_prompt
from vision.video_sampling import sample_video_frames

app = FastAPI(title="Vision Worker", version="1.0.0")


def _backend():
    if vision_config.backend == "vllm":
        from vision.backends.granite_vllm import GraniteVLLMBackend

        return GraniteVLLMBackend()
    return GraniteHFBackend()


_vision_backend = _backend()


def _flatten_entities(items: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    dish: List[str] = []
    rest: List[str] = []
    loc: List[str] = []
    for item in items:
        entities = item.get("entities", {}) if isinstance(item, dict) else {}
        dish.extend(entities.get("dish_names", []) if isinstance(entities.get("dish_names"), list) else [])
        rest.extend(
            entities.get("restaurant_names", []) if isinstance(entities.get("restaurant_names"), list) else []
        )
        loc.extend(
            entities.get("location_mentions", []) if isinstance(entities.get("location_mentions"), list) else []
        )
    return {
        "dish_names": list(dict.fromkeys(dish)),
        "restaurant_names": list(dict.fromkeys(rest)),
        "location_mentions": list(dict.fromkeys(loc)),
    }


def _to_extraction_payload(raw: Dict[str, Any], media_kind: str, source_media: str) -> Dict[str, Any]:
    metadata = raw.get("post_metadata", {}) if isinstance(raw.get("post_metadata"), dict) else {}
    entities = raw.get("entities", {}) if isinstance(raw.get("entities"), dict) else {}
    media = {"image_urls": [], "video_urls": []}
    if media_kind == "image":
        media["image_urls"] = [source_media]
    else:
        media["video_urls"] = [source_media]
    body = raw.get("visible_text")
    if not isinstance(body, str):
        body = None
    return {
        "post_id": metadata.get("post_id"),
        "subreddit": metadata.get("subreddit"),
        "title": metadata.get("post_title"),
        "body": body,
        "author": metadata.get("author_name"),
        "author_id": metadata.get("author_id") or metadata.get("author_name"),
        "created_at": metadata.get("created_at"),
        "upvotes": metadata.get("upvotes"),
        "downvotes": metadata.get("downvotes"),
        "comments_count": metadata.get("comments_count"),
        "permalink": metadata.get("permalink"),
        "media": media,
        "comments": [],
        "platform": "reddit",
        "entities": entities,
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "backend": vision_config.backend}


@app.post("/vision/image/extract")
async def extract_image(file: UploadFile = File(...)) -> Dict[str, Any]:
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / (file.filename or "upload_image")
        path.write_bytes(await file.read())
        raw = _vision_backend.generate_from_image(path, combined_image_prompt())
    return _to_extraction_payload(raw, media_kind="image", source_media=file.filename or "upload_image")


@app.post("/vision/video/extract")
async def extract_video(
    file: UploadFile = File(...),
    sample_every_seconds: int = Form(default=3),
) -> Dict[str, Any]:
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        video_path = base / (file.filename or "upload_video")
        video_path.write_bytes(await file.read())
        frames = sample_video_frames(
            video_path=video_path,
            output_dir=base / "frames",
            sample_every_seconds=sample_every_seconds,
        )
        frame_outputs = [_vision_backend.generate_from_image(frame, combined_video_prompt()) for frame in frames[:32]]
        merged_visible_text = "\n".join(
            [o.get("visible_text", "") for o in frame_outputs if isinstance(o.get("visible_text"), str)]
        ).strip()
        merged_entities = _flatten_entities(frame_outputs)
        raw = {
            "visible_text": merged_visible_text if merged_visible_text else None,
            "post_metadata": {},
            "entities": merged_entities,
        }
    return _to_extraction_payload(raw, media_kind="video", source_media=file.filename or "upload_video")

