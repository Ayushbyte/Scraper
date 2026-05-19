from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict


class VisionBackend(ABC):
    @abstractmethod
    def generate_from_image(self, image_path: Path, prompt: str) -> Dict[str, Any]:
        raise NotImplementedError

