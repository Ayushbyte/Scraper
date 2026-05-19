from __future__ import annotations

from typing import Any, Dict, List, Optional

from .normalizer import clean_text, to_utc_iso


def _collect_media(post_data: Dict[str, Any]) -> Dict[str, List[str]]:
    images: List[str] = []
    videos: List[str] = []

    preview = post_data.get("preview", {})
    for image in preview.get("images", []) if isinstance(preview, dict) else []:
        source = image.get("source", {})
        url = source.get("url")
        if isinstance(url, str):
            images.append(url)

    maybe_image = post_data.get("url_overridden_by_dest")
    if isinstance(maybe_image, str) and any(
        maybe_image.lower().endswith(ext) for ext in (".jpg", ".jpeg", ".png", ".webp", ".gif")
    ):
        images.append(maybe_image)

    reddit_video = (post_data.get("media") or {}).get("reddit_video")
    if isinstance(reddit_video, dict):
        fallback_url = reddit_video.get("fallback_url")
        if isinstance(fallback_url, str):
            videos.append(fallback_url)

    unique_images = list(dict.fromkeys(images))
    unique_videos = list(dict.fromkeys(videos))
    return {"image_urls": unique_images, "video_urls": unique_videos}


def _parse_comment_node(node: Dict[str, Any], output: List[Dict[str, Any]]) -> None:
    if node.get("kind") != "t1":
        return
    data = node.get("data", {}) or {}
    created = to_utc_iso(data.get("created_utc"))

    replies_raw = data.get("replies")
    reply_children: List[Dict[str, Any]] = []
    if isinstance(replies_raw, dict):
        reply_children = (
            replies_raw.get("data", {}).get("children", [])  # type: ignore[union-attr]
            if isinstance(replies_raw.get("data"), dict)
            else []
        )

    output.append(
        {
            "comment_id": data.get("id"),
            "comment_author": data.get("author"),
            "comment_text": clean_text(data.get("body")),
            "created_at": created,
            "engagement": {
                "upvotes": data.get("score"),
                "replies_count": len([c for c in reply_children if c.get("kind") == "t1"]),
            },
        }
    )

    for child in reply_children:
        _parse_comment_node(child, output)


def parse_reddit_json(payload: List[Dict[str, Any]]) -> Dict[str, Any]:
    post_node = (
        payload[0].get("data", {}).get("children", [{}])[0].get("data", {})
        if payload
        else {}
    )
    comments_tree = (
        payload[1].get("data", {}).get("children", [])
        if len(payload) > 1 and isinstance(payload[1], dict)
        else []
    )

    comments: List[Dict[str, Any]] = []
    for node in comments_tree:
        _parse_comment_node(node, comments)

    return {
        "post_id": post_node.get("id"),
        "subreddit": post_node.get("subreddit"),
        "title": clean_text(post_node.get("title")),
        "body": clean_text(post_node.get("selftext")),
        "author": post_node.get("author"),
        "author_id": post_node.get("author_fullname") or post_node.get("author"),
        "created_at": to_utc_iso(post_node.get("created_utc")),
        "upvotes": post_node.get("score"),
        "downvotes": post_node.get("downs"),
        "comments_count": post_node.get("num_comments"),
        "permalink": post_node.get("permalink"),
        "media": _collect_media(post_node),
        "comments": comments,
    }


def parse_reddit_html_minimal(parsed_html_data: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "post_id": None,
        "subreddit": parsed_html_data.get("subreddit"),
        "title": parsed_html_data.get("title"),
        "body": parsed_html_data.get("selftext"),
        "author": parsed_html_data.get("author"),
        "author_id": parsed_html_data.get("author"),
        "created_at": None,
        "upvotes": None,
        "downvotes": None,
        "comments_count": None,
        "permalink": None,
        "media": {"image_urls": [], "video_urls": []},
        "comments": [],
    }

