import asyncio
import logging

from celery import shared_task

from app.db.database import AsyncSessionLocal
from app.repositories.batch_repository import BatchRepository
from app.services.analysis_service import AnalysisService

logger = logging.getLogger(__name__)


@shared_task
def process_batch(batch_id: str):
    """
    Celery entry point.
    """
    asyncio.run(process_batch_async(batch_id))


async def process_batch_async(batch_id: str):
    """
    Process a batch asynchronously.
    """

    logger.info("Processing batch %s", batch_id)

    try:
        async with AsyncSessionLocal() as db:

            repository = BatchRepository(db)
            analysis_service = AnalysisService()

            # -------------------------------------------------
            # Step 5.5.4 - Load Batch
            # -------------------------------------------------

            # TODO:
            # batch = await repository.get_batch(batch_id)

            # -------------------------------------------------
            # Step 5.5.5 - Update Batch Status
            # -------------------------------------------------

            # TODO

            # -------------------------------------------------
            # Step 5.5.6 - Load Batch Items
            # -------------------------------------------------

            # TODO

            # -------------------------------------------------
            # Step 5.5.7 - Process Each Item
            # -------------------------------------------------

            # TODO

            # -------------------------------------------------
            # Step 5.5.8 - Update Counters
            # -------------------------------------------------

            # TODO

            # -------------------------------------------------
            # Step 5.5.9 - Mark Batch Completed
            # -------------------------------------------------

            # TODO

            logger.info("Batch %s processed successfully.", batch_id)

    except Exception as exc:
        logger.exception(
            "Unexpected error while processing batch %s: %s",
            batch_id,
            exc,
        )

        if "db" in locals():
            await db.rollback()

        raise
