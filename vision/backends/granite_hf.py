from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import torch

from vision.backends.base import VisionBackend
from vision.config import vision_config


class GraniteHFBackend(VisionBackend):
    def __init__(self) -> None:
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.processor = None
        self.model = None

    def _lazy_load(self) -> None:
        if self.processor is not None and self.model is not None:
            return
        try:
            from transformers import AutoModelForVision2Seq, AutoProcessor
        except ImportError as exc:
            raise RuntimeError(
                "transformers>=4.49 is required for Granite Vision HF backend "
                "(missing AutoModelForVision2Seq)."
            ) from exc
        self.processor = AutoProcessor.from_pretrained(vision_config.model_path)
        self.model = AutoModelForVision2Seq.from_pretrained(vision_config.model_path).to(self.device)

    def generate_from_image(self, image_path: Path, prompt: str) -> Dict[str, Any]:
        if vision_config.use_mock:
            return _mock_response(image_path, prompt)

        self._lazy_load()
        conversation = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "url": str(image_path)},
                    {"type": "text", "text": prompt},
                ],
            }
        ]
        inputs = self.processor.apply_chat_template(  # type: ignore[union-attr]
            conversation,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        ).to(self.device)
        output = self.model.generate(**inputs, max_new_tokens=vision_config.max_tokens)  # type: ignore[union-attr]
        text = self.processor.decode(output[0], skip_special_tokens=True)  # type: ignore[union-attr]
        return _safe_json_parse(text, image_path=image_path)


def _safe_json_parse(text: str, image_path: Path) -> Dict[str, Any]:
    try:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        pass
    return {
        "visible_text": text.strip(),
        "post_metadata": {},
        "entities": {},
        "source_file": image_path.name,
    }


def _mock_response(image_path: Path, prompt: str) -> Dict[str, Any]:
    return {
        "visible_text": f"MOCK_OUTPUT for {image_path.name}",
        "post_metadata": {"post_title": None, "author_name": None},
        "entities": {"dish_names": [], "restaurant_names": [], "location_mentions": []},
        "prompt_used": prompt,
    }

