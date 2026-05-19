from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import load_links
from .fetcher import RedditFetcher
from .logger import build_logger
from .ocr_fallback import extract_text_from_image_url
from .parser import parse_reddit_html_minimal, parse_reddit_json
from .schema_mapper import SchemaMapper
from .validator import find_missing_fields, validate_against_template
from .writer import write_merged, write_record


@dataclass
class ThreadSummary:
    post_url: str
    title: Optional[str]
    subreddit: Optional[str]
    comments_extracted: int
    used_ocr: bool
    missing_fields_count: int
    valid: bool
    validation_errors: List[str]


class RedditIngestionPipeline:
    def __init__(
        self,
        format_path: Path,
        links_path: Path,
        output_dir: Path,
        use_playwright: bool = False,
        use_ocr: bool = True,
    ) -> None:
        self.logger = build_logger()
        self.template = json.loads(format_path.read_text(encoding="utf-8"))
        self.links = load_links(links_path)
        self.output_dir = output_dir
        self.fetcher = RedditFetcher(use_playwright=use_playwright)
        self.mapper = SchemaMapper(self.template)
        self.use_ocr = use_ocr

    def run(self, limit: Optional[int] = None, merged_output: Optional[Path] = None) -> List[ThreadSummary]:
        summaries: List[ThreadSummary] = []
        records: List[Dict[str, Any]] = []
        urls = self.links[:limit] if limit else self.links

        self.logger.info("Loaded %s URL(s) from input list", len(urls))
        for url in urls:
            summary, record = self._process_url(url)
            summaries.append(summary)
            if record is not None:
                records.append(record)

        if merged_output:
            write_merged(merged_output, records)
            self.logger.info("Wrote merged output to %s", merged_output)
        return summaries

    def _process_url(self, url: str) -> tuple[ThreadSummary, Optional[Dict[str, Any]]]:
        fetch_result = self.fetcher.fetch(url)
        extracted: Dict[str, Any]
        if fetch_result.json_payload is not None:
            extracted = parse_reddit_json(fetch_result.json_payload)
        elif fetch_result.html_payload:
            extracted = parse_reddit_html_minimal(
                self.fetcher.parse_html_post_minimum(fetch_result.html_payload)
            )
        else:
            extracted = parse_reddit_html_minimal({})

        used_ocr = False
        ocr_text: Optional[str] = None
        if self.use_ocr and not extracted.get("body"):
            image_urls = extracted.get("media", {}).get("image_urls", [])
            for image_url in image_urls:
                ocr_text = extract_text_from_image_url(image_url)
                if ocr_text:
                    used_ocr = True
                    break

        record = self.mapper.map_record(fetch_result.canonical_url, extracted, ocr_text=ocr_text)
        is_valid, errors = validate_against_template(self.template, record)
        missing_fields = find_missing_fields(record)

        out_path = write_record(self.output_dir, record)
        if fetch_result.errors:
            for err in fetch_result.errors:
                self.logger.warning("%s | %s", fetch_result.canonical_url, err)

        self.logger.info(
            "Extracted %s -> %s (comments=%s, ocr=%s, missing=%s, valid=%s)",
            fetch_result.canonical_url,
            out_path.name,
            len(record.get("comments", [])),
            used_ocr,
            len(missing_fields),
            is_valid,
        )

        summary = ThreadSummary(
            post_url=record["source"]["post_url"],
            title=record["post_metadata"]["post_title"],
            subreddit=record["source"]["sub_platform"],
            comments_extracted=len(record.get("comments", [])),
            used_ocr=used_ocr,
            missing_fields_count=len(missing_fields),
            valid=is_valid,
            validation_errors=errors,
        )
        return summary, record

