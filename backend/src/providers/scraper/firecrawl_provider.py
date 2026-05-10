import logging
import httpx
from typing import Optional
from src.providers.interfaces.scraper_interface import IScraperProvider

logger = logging.getLogger(__name__)

class FirecrawlProvider(IScraperProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.firecrawl.dev/v1/scrape"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

    async def scrape_to_markdown(self, url: str, max_chars: int) -> Optional[str]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json={
                        "url": url,
                        "formats": ["markdown"],
                        "onlyMainContent": True,
                    },
                )

                if response.status_code != 200:
                    logger.warning(f"Firecrawl returned {response.status_code} for {url}")
                    return None

                data = response.json()
                if data.get("success") or "data" in data:
                    markdown = data.get("data", {}).get("markdown", "")
                    trimmed = markdown[:max_chars]
                    logger.info(f"Firecrawl scraped {url} — {len(trimmed)} chars")
                    return trimmed
                else:
                    logger.warning(f"Firecrawl returned empty data for {url}")
                    return None

            except httpx.TimeoutException:
                logger.error(f"Firecrawl timeout for {url}")
                return None
            except Exception as e:
                logger.error(f"Firecrawl unexpected error for {url}: {e}")
                return None
