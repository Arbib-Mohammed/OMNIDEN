import json
import logging
from typing import List, Type
from google import genai
from google.genai import types
from pydantic import BaseModel
from src.providers.interfaces.llm_interface import ILLMProvider

logger = logging.getLogger(__name__)

# The JSON schema Gemini must follow — maps 1-to-1 with Product.from_scraped() parameters
PRODUCT_EXTRACTION_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "source_name":           {"type": "STRING",  "description": "Name of the online store"},
            "source_url":            {"type": "STRING",  "description": "Exact purchase URL"},
            "title":                 {"type": "STRING",  "description": "Exact product title from the page"},
            "price":                 {"type": "NUMBER",  "description": "Numeric price as a pure float"},
            "currency":              {"type": "STRING",  "description": "ISO 4217 code: EUR, USD, MAD, GBP, CHF"},
            "brand":                 {"type": "STRING",  "description": "Product brand or null"},
            "model_number":          {"type": "STRING",  "description": "Model identifier or null"},
            "is_available":          {"type": "BOOLEAN", "description": "true if in stock"},
            "extraction_confidence": {"type": "NUMBER",  "description": "Confidence 0.0 to 1.0"},
            "specifications":        {
                "type": "OBJECT",
                "description": "Key technical specs (storage, color, ram, etc.)",
            },
            "image_urls":            {
                "type": "ARRAY",
                "items": {"type": "STRING"},
                "description": "List of valid image URLs for the product",
            },
        },
        "required": ["source_name", "source_url", "title", "price", "currency"],
    },
}


class GeminiProvider(ILLMProvider):
    def __init__(self, api_key: str, model_name: str):
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    async def extract_products(self, prompt: str, schema_class: Type[BaseModel]) -> List[BaseModel]:
        try:
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    response_mime_type="application/json",
                    response_schema=PRODUCT_EXTRACTION_SCHEMA,
                ),
            )

            raw_text = response.text or ""
            logger.info(f"Gemini raw response length: {len(raw_text)} chars")

            raw_items = json.loads(raw_text)

            # Build full Product objects using the factory method
            products = []
            for item in raw_items:
                try:
                    product = schema_class.from_scraped(
                        source_name=item["source_name"],
                        source_url=item["source_url"],
                        title=item["title"],
                        price=float(item["price"]),
                        currency=item.get("currency", "EUR"),
                        brand=item.get("brand"),
                        model_number=item.get("model_number"),
                        is_available=item.get("is_available", True),
                        extraction_confidence=float(item.get("extraction_confidence", 1.0)),
                        specifications=item.get("specifications") or {},
                        image_urls=item.get("image_urls") or [],
                    )
                    products.append(product)
                except Exception as e:
                    logger.warning(f"Skipping malformed product item: {item} — Error: {e}")

            logger.info(f"Gemini extracted {len(products)} valid Product objects")
            return products

        except json.JSONDecodeError as e:
            logger.error(f"Gemini returned invalid JSON: {e}")
            return []
        except Exception as e:
            logger.error(f"Gemini extraction failed: {e}")
            return []
