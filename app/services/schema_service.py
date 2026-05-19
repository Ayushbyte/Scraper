from __future__ import annotations

from typing import Any, Dict

from app.core.schema import SchemaRegistry
from app.core.settings import settings
from app.models.extraction import NormalizedExtraction
from reddit_ingest.schema_mapper import SchemaMapper


class SchemaService:
    def __init__(self) -> None:
        self.registry = SchemaRegistry(settings.format_path)
        self.mapper = SchemaMapper(self.registry.template)

    def map_and_validate(self, extraction: NormalizedExtraction) -> Dict[str, Any]:
        canonical_url = extraction.canonical_url or "https://www.reddit.com"
        payload = extraction.model_dump()
        record = self.mapper.map_record(
            canonical_url=canonical_url,
            extracted=payload,
            ocr_text=extraction.body if extraction.body else None,
        )
        entities = payload.get("entities", {})
        if isinstance(entities, dict):
            dish_names = entities.get("dish_names")
            restaurant_names = entities.get("restaurant_names")
            location_mentions = entities.get("location_mentions")
            if isinstance(dish_names, list):
                record["mentioned_entities_raw"]["dish_names"] = dish_names
            if isinstance(restaurant_names, list):
                record["mentioned_entities_raw"]["restaurant_names"] = restaurant_names
            if isinstance(location_mentions, list):
                record["mentioned_entities_raw"]["location_mentions"] = location_mentions
                if location_mentions:
                    record["location_data"]["location_text"] = location_mentions[0]
        valid, errors = self.registry.validate_record(record)
        if not valid:
            raise ValueError(f"Schema validation failed: {errors}")
        return record

