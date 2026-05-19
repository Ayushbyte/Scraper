from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, Tuple

from reddit_ingest.validator import validate_against_template


class SchemaRegistry:
    def __init__(self, format_path: Path):
        self._template = json.loads(format_path.read_text(encoding="utf-8"))

    @property
    def template(self) -> Dict[str, Any]:
        return deepcopy(self._template)

    def build_null_record(self) -> Dict[str, Any]:
        return _nullify_template(self._template)

    def validate_record(self, record: Dict[str, Any]) -> Tuple[bool, list[str]]:
        return validate_against_template(self._template, record)


def _nullify_template(template: Any) -> Any:
    if isinstance(template, dict):
        return {k: _nullify_template(v) for k, v in template.items()}
    if isinstance(template, list):
        return []
    return None

