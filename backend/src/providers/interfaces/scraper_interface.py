from abc import ABC, abstractmethod
from typing import Optional

class IScraperProvider(ABC):
    """Interface for scraping services (e.g. Firecrawl, Playwright)"""
    
    @abstractmethod
    async def scrape_to_markdown(self, url: str, max_chars: int) -> Optional[str]:
        """
        Scrapes a URL and returns clean Markdown content, limited to max_chars.
        Returns None if scraping fails.
        """
        pass
