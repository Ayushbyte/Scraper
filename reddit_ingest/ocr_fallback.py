from __future__ import annotations

import io
from typing import Optional

import requests


def extract_text_from_image_url(image_url: str, timeout_seconds: int = 15) -> Optional[str]:
    try:
        from PIL import Image
        import pytesseract
    except Exception:
        return None

    try:
        response = requests.get(image_url, timeout=timeout_seconds)
        if response.status_code != 200:
            return None
        content_type = response.headers.get("content-type", "")
        if "image" not in content_type:
            return None
        image = Image.open(io.BytesIO(response.content))
        text = pytesseract.image_to_string(image).strip()
        if len(text) < 20:
            return None
        return text
    except Exception:
        return None

