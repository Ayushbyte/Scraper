from __future__ import annotations

import re
from pathlib import Path
from typing import List

URL_PATTERN = re.compile(r"https?://[^\s)]+", re.IGNORECASE)


def load_links(links_path: Path) -> List[str]:
    urls: List[str] = []
    for line in links_path.read_text(encoding="utf-8").splitlines():
        matches = URL_PATTERN.findall(line.strip())
        for url in matches:
            cleaned = url.rstrip(".,)")
            urls.append(cleaned)
    # Deterministic ordering with stable de-duplication.
    seen = set()
    deduped: List[str] = []
    for url in urls:
        if url not in seen:
            deduped.append(url)
            seen.add(url)
    return deduped

