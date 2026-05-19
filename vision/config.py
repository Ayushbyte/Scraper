from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class VisionConfig:
    model_path: str = os.getenv("VISION_MODEL_PATH", "ibm-granite/granite-vision-3.3-2b")
    backend: str = os.getenv("VISION_BACKEND", "hf")
    max_tokens: int = int(os.getenv("VISION_MAX_TOKENS", "160"))
    temperature: float = float(os.getenv("VISION_TEMPERATURE", "0.2"))
    use_mock: bool = os.getenv("VISION_MOCK", "false").lower() == "true"


vision_config = VisionConfig()

