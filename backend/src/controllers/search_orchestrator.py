import asyncio
import logging
from typing import List
from src.controllers.base import BaseController
from src.helpers.prompts import SHOPCENTRAL_EXTRACTION_PROMPT
from src.models.schemas.product import Product

logger = logging.getLogger(__name__)

class SearchOrchestrator(BaseController):
    """
    Orchestrates the Exa -> Firecrawl -> Gemini search pipeline.
    """
    def __init__(self):
        super().__init__()
        # Instantiate providers using the factory
        self.search_provider = self.factory.get_search_provider()
        self.scraper_provider = self.factory.get_scraper_provider()
        self.llm_provider = self.factory.get_llm_provider()

    async def run_pipeline(self, query: str, country: str = "france") -> List[Product]:
        # ── Step 1: Search for URLs ────────────────────────────────
        logger.info(f"[1/3] Starting Exa search for: '{query}' in '{country}'")
        urls = await self.search_provider.search(
            query=query,
            country=country,
            limit=self.settings.MAX_SEARCH_RESULTS,
        )

        if not urls:
            logger.warning("[1/3] No URLs found. Aborting pipeline.")
            return []

        logger.info(f"[1/3] Found {len(urls)} URLs")
        for i, url in enumerate(urls, 1):
            logger.debug(f"  [{i}] {url}")

        # ── Step 2: Scrape URLs concurrently ───────────────────────
        logger.info(f"[2/3] Scraping {len(urls)} URLs via Firecrawl...")

        scrape_tasks = [
            self.scraper_provider.scrape_to_markdown(url, self.settings.MAX_SCRAPE_CHARS)
            for url in urls
        ]
        scraped_results = await asyncio.gather(*scrape_tasks)

        # Format successful scrapes
        formatted_markdowns = []
        for i, (url, md) in enumerate(zip(urls, scraped_results), 1):
            if md:
                formatted_markdowns.append(f"--- SITE {i} ---\nURL: {url}\nCONTENU:\n{md}\n")
            else:
                logger.warning(f"[2/3] Scrape failed for URL #{i}: {url}")

        if not formatted_markdowns:
            logger.error("[2/3] All scrapes failed. Aborting pipeline.")
            return []

        logger.info(f"[2/3] Successfully scraped {len(formatted_markdowns)}/{len(urls)} sites")

        # ── Step 3: Extract products with LLM ──────────────────────
        logger.info("[3/3] Sending scraped data to Gemini for extraction...")

        prompt = SHOPCENTRAL_EXTRACTION_PROMPT.format(
            query=query,
            scraped_data="\n".join(formatted_markdowns),
        )
        logger.debug(f"[3/3] Prompt length: {len(prompt)} chars")

        products = await self.llm_provider.extract_products(prompt, Product)

        if not products:
            logger.warning("[3/3] Gemini returned 0 products. Check prompt or scraped data quality.")
        else:
            logger.info(f"[3/3] Extracted {len(products)} products successfully")
            for p in products:
                logger.info(f"  🏪 {p.source_name} — {p.title} — {p.price} {p.currency}")

        return products
