from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup

from .normalizer import canonicalize_reddit_url

USER_AGENT = "reddit-ingest/1.0 (no-auth; +https://reddit.com)"


@dataclass
class FetchResult:
    canonical_url: str
    json_payload: Optional[List[Dict[str, Any]]]
    html_payload: Optional[str]
    errors: List[str]


class RedditFetcher:
    def __init__(self, timeout_seconds: int = 20, use_playwright: bool = False):
        self.timeout_seconds = timeout_seconds
        self.use_playwright = use_playwright

    def fetch(self, url: str) -> FetchResult:
        canonical = canonicalize_reddit_url(url)
        errors: List[str] = []

        json_payload = self._fetch_public_json(canonical, errors)
        if json_payload is not None:
            return FetchResult(canonical, json_payload, None, errors)

        html_payload = self._fetch_html(canonical, errors)
        if html_payload and self.use_playwright:
            hydrated_json = self._fetch_with_playwright(canonical, errors)
            if hydrated_json is not None:
                return FetchResult(canonical, hydrated_json, html_payload, errors)

        return FetchResult(canonical, None, html_payload, errors)

    def _fetch_public_json(
        self, canonical_url: str, errors: List[str]
    ) -> Optional[List[Dict[str, Any]]]:
        json_url = f"{canonical_url}.json?raw_json=1&sort=top"
        try:
            response = requests.get(
                json_url,
                headers={"User-Agent": USER_AGENT},
                timeout=self.timeout_seconds,
            )
            if response.status_code == 200:
                payload = response.json()
                if isinstance(payload, list):
                    return payload
                errors.append(f"Unexpected JSON payload shape from {json_url}")
                return None
            errors.append(f"JSON endpoint status {response.status_code} for {json_url}")
        except requests.RequestException as exc:
            errors.append(f"JSON request failed: {exc}")
        except ValueError as exc:
            errors.append(f"JSON decode failed: {exc}")
        return None

    def _fetch_html(self, canonical_url: str, errors: List[str]) -> Optional[str]:
        try:
            response = requests.get(
                canonical_url,
                headers={"User-Agent": USER_AGENT},
                timeout=self.timeout_seconds,
            )
            if response.status_code == 200:
                return response.text
            errors.append(f"HTML endpoint status {response.status_code} for {canonical_url}")
        except requests.RequestException as exc:
            errors.append(f"HTML request failed: {exc}")
        return None

    def _fetch_with_playwright(
        self, canonical_url: str, errors: List[str]
    ) -> Optional[List[Dict[str, Any]]]:
        try:
            from playwright.sync_api import sync_playwright
        except Exception as exc:  # pragma: no cover - optional dependency path
            errors.append(f"Playwright unavailable: {exc}")
            return None

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(canonical_url, timeout=self.timeout_seconds * 1000)
                page.wait_for_timeout(2500)
                script_content = page.eval_on_selector(
                    "script[id='data']", "el => el ? el.textContent : null"
                )
                browser.close()
            if not script_content:
                errors.append("Playwright loaded page but could not find embedded JSON")
                return None
            data_blob = json.loads(script_content)
            if isinstance(data_blob, list):
                return data_blob
            errors.append("Playwright embedded JSON had unsupported shape")
        except Exception as exc:  # pragma: no cover - network/browser variability
            errors.append(f"Playwright fallback failed: {exc}")
        return None

    @staticmethod
    def parse_html_post_minimum(html_payload: str) -> Dict[str, Any]:
        soup = BeautifulSoup(html_payload, "html.parser")
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else None
        return {
            "title": title,
            "selftext": None,
            "author": None,
            "subreddit": None,
        }

