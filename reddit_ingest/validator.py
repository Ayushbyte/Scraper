from __future__ import annotations

from typing import Any, Dict, List, Tuple


def _validate_shape(template: Any, value: Any, path: str, errors: List[str]) -> None:
    if isinstance(template, dict):
        if not isinstance(value, dict):
            errors.append(f"{path}: expected object")
            return
        template_keys = list(template.keys())
        value_keys = list(value.keys())
        if template_keys != value_keys:
            errors.append(f"{path}: key order/keys mismatch")
            return
        for key in template_keys:
            next_path = f"{path}.{key}" if path else key
            _validate_shape(template[key], value[key], next_path, errors)
        return

    if isinstance(template, list):
        if not isinstance(value, list):
            errors.append(f"{path}: expected array")
            return
        if not template:
            return
        item_template = template[0]
        for idx, item in enumerate(value):
            _validate_shape(item_template, item, f"{path}[{idx}]", errors)
        return

    # Primitive template values are sample values; output can be null or primitive.
    if value is not None and isinstance(template, str) and not isinstance(value, str):
        errors.append(f"{path}: expected string or null")
    if value is not None and isinstance(template, int) and not isinstance(value, int):
        errors.append(f"{path}: expected integer or null")


def validate_against_template(template: Dict[str, Any], record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    _validate_shape(template, record, "", errors)
    if not record.get("post_id"):
        errors.append("post_id missing")
    if record.get("source", {}).get("platform") != "reddit":
        errors.append("source.platform must be reddit")
    if not record.get("source", {}).get("post_url"):
        errors.append("source.post_url missing")
    return (len(errors) == 0, errors)


def find_missing_fields(record: Any, path: str = "") -> List[str]:
    missing: List[str] = []
    if isinstance(record, dict):
        for key, value in record.items():
            next_path = f"{path}.{key}" if path else key
            missing.extend(find_missing_fields(value, next_path))
    elif isinstance(record, list):
        return missing
    else:
        if record is None:
            missing.append(path)
    return missing

