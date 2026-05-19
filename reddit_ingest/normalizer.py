from __future__ import annotations

import html
import re
from datetime import datetime, timezone
from typing import Iterable, List, Optional, Tuple
from urllib.parse import urlparse


def to_utc_iso(created_utc: Optional[float]) -> Optional[str]:
    if created_utc is None:
        return None
    try:
        dt = datetime.fromtimestamp(float(created_utc), tz=timezone.utc)
        return dt.isoformat().replace("+00:00", "Z")
    except (TypeError, ValueError, OSError):
        return None


def clean_text(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    cleaned = html.unescape(value).strip()
    return cleaned or None


def canonicalize_reddit_url(url: str) -> str:
    parsed = urlparse(url)
    netloc = parsed.netloc.lower().replace("old.reddit.com", "www.reddit.com")
    path = parsed.path.rstrip("/")
    if not path:
        path = "/"
    return f"https://{netloc}{path}"


def extract_post_id(url: str) -> Optional[str]:
    match = re.search(r"/comments/([a-z0-9]+)/", url, flags=re.IGNORECASE)
    if match:
        return match.group(1)
    match = re.search(r"/comments/([a-z0-9]+)$", url, flags=re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def detect_language(text: str) -> Optional[str]:
    if not text:
        return None
    ascii_chars = sum(1 for c in text if ord(c) < 128 and c.isalpha())
    alpha_chars = sum(1 for c in text if c.isalpha())
    if alpha_chars == 0:
        return None
    return "en" if (ascii_chars / alpha_chars) >= 0.7 else None


def extract_sub_platform(subreddit: Optional[str]) -> Optional[str]:
    if not subreddit:
        return None
    return f"r/{subreddit}"


LOCATION_PATTERN = re.compile(
    r"(?:\bin\b|\bnear\b|\baround\b)\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){0,2})"
)
RESTAURANT_PATTERN = re.compile(
    r"(?:\bat\b|\bfrom\b)\s+([A-Z][A-Za-z0-9&'\-]+(?:\s+[A-Z][A-Za-z0-9&'\-]+){0,3})"
)
DISH_PATTERN = re.compile(
    r"(?:\bhad\b|\bordered\b|\bate\b|\btried\b|\brecommend(?:ed)?\b|\bloved\b)\s+"
    r"([A-Za-z][A-Za-z0-9&'\-]*(?:\s+[A-Za-z][A-Za-z0-9&'\-]*){0,4})",
    re.IGNORECASE,
)

NOISE_WORDS = {
    "the",
    "this",
    "that",
    "something",
    "always",
    "and",
    "or",
    "but",
    "im",
    "i'm",
}


def _dedupe_keep_order(values: Iterable[str]) -> List[str]:
    output: List[str] = []
    seen = set()
    for value in values:
        normalized = value.strip()
        if not normalized:
            continue
        key = normalized.lower()
        if key in seen:
            continue
        seen.add(key)
        output.append(normalized)
    return output


def _clean_candidate(value: str) -> Optional[str]:
    candidate = value.replace("\n", " ").strip(" .,:;!?-")
    candidate = re.sub(r"\s+", " ", candidate)
    if not candidate:
        return None
    if len(candidate) > 45:
        return None
    if candidate.lower() in NOISE_WORDS:
        return None
    return candidate


def extract_entities(*texts: Optional[str]) -> Tuple[List[str], List[str], List[str]]:
    corpus = "\n".join([t for t in texts if t])
    if not corpus:
        return [], [], []
    location_mentions = _dedupe_keep_order(
        [m for m in (_clean_candidate(v) for v in LOCATION_PATTERN.findall(corpus)) if m]
    )
    restaurant_names = _dedupe_keep_order(
        [m for m in (_clean_candidate(v) for v in RESTAURANT_PATTERN.findall(corpus)) if m]
    )
    dish_names = _dedupe_keep_order(
        [m for m in (_clean_candidate(v) for v in DISH_PATTERN.findall(corpus)) if m]
    )
    return dish_names, restaurant_names, location_mentions

