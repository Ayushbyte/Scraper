from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from PIL import Image

from vision.backends.base import VisionBackend
from vision.config import vision_config


class GraniteVLLMBackend(VisionBackend):
    def __init__(self) -> None:
        from vllm import LLM, SamplingParams

        self.model = LLM(model=vision_config.model_path)
        self.sampling_params = SamplingParams(
            temperature=vision_config.temperature,
            max_tokens=vision_config.max_tokens,
        )

    def generate_from_image(self, image_path: Path, prompt: str) -> Dict[str, Any]:
        image_token = "<image>"
        system_prompt = (
            "<|system|>\nA chat between a curious user and an artificial intelligence assistant."
            " The assistant gives helpful, detailed, and polite answers.\n"
        )
        full_prompt = f"{system_prompt}<|user|>\n{image_token}\n{prompt}\n<|assistant|>\n"
        image = Image.open(image_path).convert("RGB")
        inputs = {"prompt": full_prompt, "multi_modal_data": {"image": image}}
        outputs = self.model.generate(inputs, sampling_params=self.sampling_params)
        text = outputs[0].outputs[0].text
        return {
            "visible_text": text.strip(),
            "post_metadata": {},
            "entities": {},
            "source_file": image_path.name,
        }

