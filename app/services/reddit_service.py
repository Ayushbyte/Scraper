from __future__ import annotations

from app.core.settings import settings
from app.models.extraction import NormalizedExtraction
from reddit_ingest.fetcher import RedditFetcher
from reddit_ingest.parser import parse_reddit_html_minimal, parse_reddit_json


class RedditIngestionService:
    def __init__(self) -> None:
        self.fetcher = RedditFetcher(use_playwright=settings.enable_playwright)

    def ingest(self, reddit_url: str) -> NormalizedExtraction:
        result = self.fetcher.fetch(reddit_url)
        if result.json_payload is not None:
            extracted = parse_reddit_json(result.json_payload)
        elif result.html_payload:
            html_min = self.fetcher.parse_html_post_minimum(result.html_payload)
            extracted = parse_reddit_html_minimal(html_min)
        else:
            extracted = parse_reddit_html_minimal({})

        return NormalizedExtraction(
            **extracted,
            canonical_url=result.canonical_url,
            platform="reddit",
        )

