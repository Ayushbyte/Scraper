from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable


def write_record(output_dir: Path, record: Dict[str, Any]) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    post_id = (record.get("post_id") or "reddit_unknown").replace("/", "_")
    out_path = output_dir / f"{post_id}.json"
    out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path


def write_merged(output_path: Path, records: Iterable[Dict[str, Any]]) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(list(records), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return output_path

