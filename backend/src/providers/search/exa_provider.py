import logging
import httpx
from typing import List
from src.providers.interfaces.search_interface import ISearchProvider

logger = logging.getLogger(__name__)

class ExaProvider(ISearchProvider):
    def __init__(self, api_key: str, include_domains: List[str] = None):
        self.api_key = api_key
        self.base_url = "https://api.exa.ai/search"
        self.include_domains = include_domains or []

    async def search(self, query: str, country: str, limit: int) -> List[str]:
        search_query = f"Buy {query} price {country} online store"

        payload = {
            "query": search_query,
            "numResults": limit,
            "useAutoprompt": True,
            "type": "neural",
        }

        # Whitelist: only search within known e-commerce stores
        if self.include_domains:
            payload["includeDomains"] = self.include_domains

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    self.base_url,
                    headers={"Content-Type": "application/json", "x-api-key": self.api_key},
                    json=payload,
                    timeout=15.0,
                )
                response.raise_for_status()
                data = response.json()
                urls = [r["url"] for r in data.get("results", [])]
                logger.info(f"Exa returned {len(urls)} URLs for query: '{query}'")
                for i, url in enumerate(urls, 1):
                    logger.info(f"  [{i}] {url}")
                return urls
            except httpx.HTTPStatusError as e:
                logger.error(f"Exa API HTTP error: {e.response.status_code} — {e.response.text}")
                return []
            except Exception as e:
                logger.error(f"Exa API unexpected error: {e}")
                return []
