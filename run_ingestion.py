from __future__ import annotations

import argparse
from pathlib import Path

from reddit_ingest.pipeline import RedditIngestionPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Reddit thread ingestion pipeline")
    parser.add_argument("--format", default="format.json", help="Path to format.json template")
    parser.add_argument("--links", default="links.md", help="Path to links file")
    parser.add_argument("--output-dir", default="output", help="Directory for per-thread JSON output")
    parser.add_argument(
        "--merged-output",
        default=None,
        help="Optional merged JSON output path (e.g. output/merged.json)",
    )
    parser.add_argument("--limit", type=int, default=None, help="Process first N URLs only")
    parser.add_argument(
        "--use-playwright",
        action="store_true",
        help="Enable Playwright fallback when JSON endpoint is unavailable",
    )
    parser.add_argument(
        "--disable-ocr",
        action="store_true",
        help="Disable OCR fallback for image text extraction",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pipeline = RedditIngestionPipeline(
        format_path=Path(args.format),
        links_path=Path(args.links),
        output_dir=Path(args.output_dir),
        use_playwright=args.use_playwright,
        use_ocr=not args.disable_ocr,
    )
    summaries = pipeline.run(
        limit=args.limit,
        merged_output=Path(args.merged_output) if args.merged_output else None,
    )

    for summary in summaries:
        print("-" * 80)
        print(f"title: {summary.title}")
        print(f"subreddit: {summary.subreddit}")
        print(f"comments_extracted: {summary.comments_extracted}")
        print(f"ocr_used: {summary.used_ocr}")
        print(f"missing_fields: {summary.missing_fields_count}")
        print(f"valid_schema_shape: {summary.valid}")
        if summary.validation_errors:
            print(f"validation_errors: {summary.validation_errors}")


if __name__ == "__main__":
    main()

