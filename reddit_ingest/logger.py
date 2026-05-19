from __future__ import annotations

import logging


def build_logger() -> logging.Logger:
    logger = logging.getLogger("reddit_ingest")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    return logger

