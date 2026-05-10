import hashlib
import asyncio
import logging
from celery import shared_task
from src.controllers.search_orchestrator import SearchOrchestrator
from src.models.schemas.product import ProductListResponse

logger = logging.getLogger(__name__)

# Note: In a full implementation, you would store the results in the DB using the query_hash.
# For now, we stub the DB interaction.

@shared_task(bind=True, max_retries=3)
def process_search_query(self, query: str, country: str = "france") -> dict:
    """
    Background Celery task to execute the search pipeline.
    Implements idempotency checks based on the query hash.
    """
    # 1. Generate Idempotency Hash (Rule 6)
    query_hash = hashlib.sha256(f"{query.lower()}_{country.lower()}".encode("utf-8")).hexdigest()

    # 2. Stub: Check Database for existing hash
    # db = get_db()
    # existing = db.query(SearchCache).filter(SearchCache.hash == query_hash).first()
    # if existing:
    #     return {"status": "SUCCESS", "cached": True, "data": existing.results}

    logger.info(f"Starting search task for: '{query}' (Hash: {query_hash[:16]}...)")

    # 3. Execute Pipeline
    orchestrator = SearchOrchestrator()

    try:
        # asyncio.run() safely creates and closes an event loop — no crash in Celery threads
        products = asyncio.run(orchestrator.run_pipeline(query, country))

        # 4. Wrap response and mock saving to DB
        response = ProductListResponse(
            query_hash=query_hash,
            items=products,
        )

        # db.add(SearchCache(hash=query_hash, results=response.model_dump()))
        # db.commit()

        logger.info(f"Search task completed: {len(products)} products found")
        return {"status": "SUCCESS", "cached": False, "data": response.model_dump()}

    except Exception as e:
        logger.error(f"Search task failed: {e}")
        # In production, we'd log this properly and perhaps update the DB status to FAILED.
        raise self.retry(exc=e, countdown=60)
